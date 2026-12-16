using Microsoft.Extensions.Hosting;
using Microsoft.Extensions.Logging;
using System.Security.Cryptography;
using System.Security.Cryptography.X509Certificates;
using System.Text.Json;

namespace Cica.Agent.Service;

internal sealed class Worker(ILogger<Worker> logger) : BackgroundService
{
    private static readonly string AgentVersion = typeof(Worker).Assembly.GetName().Version?.ToString(3)
        ?? "0.0.0";

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        // O catálogo de consultas é conferido na subida, e não na primeira leitura:
        // um hash divergente tem de derrubar o serviço com a razão no log, em vez de
        // falhar calado no meio de um ciclo noturno.
        try
        {
            DatasetCatalog.SelfVerify();
            NativeLedgerPlan.SelfVerify();
            NativeTitlePlan.SelfVerify();
            NativeSourcePlan.SelfVerify();
        }
        catch (InvalidOperationException error)
        {
            logger.LogCritical("CICA agent dataset catalog is invalid: {Reason}", error.Message);
            AgentRuntimeStatus.Write("catalog_error",
                "O catálogo de consultas do agente não confere. Reinstale o pacote.");
            throw;
        }

        TimeSpan retryDelay = TimeSpan.FromMinutes(1);
        var nativeCycle = new NativeCollectionCycle();
        var sourceBatch = new NativeSourceBatch();
        while (!stoppingToken.IsCancellationRequested)
        {
            bool moreSources = false;
            try
            {
                if (!File.Exists(AgentConfig.FilePath))
                {
                    nativeCycle.Reset();
                    logger.LogInformation("CICA Agent is awaiting local configuration");
                    AgentRuntimeStatus.Write("awaiting_configuration",
                        "Aguardando configuração local no configurador CICA.");
                    await Task.Delay(TimeSpan.FromSeconds(15), stoppingToken);
                    continue;
                }
                AgentConfig config = AgentConfig.Load();
                config.Validate();
                AgentRuntimeStatus.Write("synchronizing", "Sincronização em andamento.");
                using var client = new AgentClient(config);
                using JsonDocument heartbeat = await client.PostAsync("api/agent/v2/heartbeat",
                    new { version = AgentVersion }, stoppingToken);
                var received = await client.GetConfigurationAsync(stoppingToken);
                bool configurationChanged = config.WindowsArchiveRoot != received.ArchiveRoot
                    || config.SyncScope?.Revision != received.Scope?.Revision;
                config = config with { WindowsArchiveRoot = received.ArchiveRoot, SyncScope = received.Scope };
                config.Validate();
                if (config.EffectiveSourceSystem == "dominio" && !string.IsNullOrWhiteSpace(config.Dsn)
                    && config.SyncScope is null)
                    throw new InvalidDataException("Configure um recorte financeiro antes de sincronizar o Domínio Local.");
                if (configurationChanged) config.Save();
                nativeCycle.Prepare(received.CollectionEnabled, config.SyncScope?.IsActiveOnly == true, configurationChanged);
                if (!received.CollectionEnabled)
                {
                    AgentRuntimeStatus.Write("awaiting_activation",
                        "Comunicação confirmada. Aguardando ativação como agente oficial pela operação CICA.");
                    retryDelay = TimeSpan.FromMinutes(1);
                    await Task.Delay(TimeSpan.FromMinutes(1), stoppingToken);
                    continue;
                }
                bool nativeReview = false;
                if (config.SyncScope is not null)
                {
                    if (nativeCycle.SynchronizePortfolio)
                        await new DominioLocalProcessor(config, client).RunOnce(stoppingToken);
                    if (config.SyncScope.IsActiveOnly)
                    {
                        var result = await nativeCycle.RunAsync(
                            cancellation => new NativeLedgerProcessor(config, client).RunOnce(cancellation),
                            cancellation => new NativeTitleProcessor(config, client).RunOnce(cancellation),
                            stoppingToken);
                        nativeReview = result.RequiresReview;
                        // D-432: fila própria e isolada; uma falha nunca derruba Razão e títulos.
                        try
                        {
                            // D-531: com fila, uma leitura atrás da outra; sem fila, um minuto de espera.
                            moreSources = await sourceBatch.RunAsync(
                                cancellation => new NativeSourceProcessor(config, client).RunOnce(cancellation),
                                stoppingToken);
                        }
                        catch (Exception error) when (
                            error is not OperationCanceledException and not AgentAuthorizationException)
                        {
                            logger.LogWarning(
                                "CICA agent source queue failed with code {Code}", error.GetType().Name);
                        }
                    }
                }
                else
                {
                    await new ProfitabilityProcessor(config, client).RunOnce(stoppingToken);
                    await new BackupProcessor(config, client).RunOnce(stoppingToken);
                    await new FileArchiveProcessor(config, client).RunOnce(stoppingToken);
                    await InboxWatcher.RunOnceAsync(config, client, stoppingToken);
                    await new FolderJobProcessor(config, client).RunOnce(stoppingToken);
                }
                // Fila própria e isolada: uma falha do Contraprova nunca derruba o ciclo
                // nem os outros processadores (só o tipo da exceção vai ao log).
                try
                {
                    await new ContraprovaProcessor(config, client).RunOnce(stoppingToken);
                }
                catch (Exception error) when (
                    error is not OperationCanceledException and not AgentAuthorizationException)
                {
                    logger.LogWarning(
                        "CICA agent contraprova queue failed with code {Code}", error.GetType().Name);
                }
                // Fila RPA (folha, FGTS, DET, FAP, admissões): também isolada das outras.
                try
                {
                    await new RpaProcessor(config, client).RunOnce(stoppingToken);
                }
                catch (Exception error) when (
                    error is not OperationCanceledException and not AgentAuthorizationException)
                {
                    logger.LogWarning(
                        "CICA agent rpa queue failed with code {Code}", error.GetType().Name);
                }
                await RenewCertificateIfNeeded(config, client, stoppingToken);
                string serverVersion = heartbeat.RootElement.GetProperty("update").GetString() ?? "";
                if (nativeReview)
                    AgentRuntimeStatus.Write("source_review_required", "Coleta nativa requer conferência no CICA. A sincronização de empresas foi preservada.");
                else if (IsNewerVersion(serverVersion, AgentVersion))
                    AgentRuntimeStatus.Write("update_available",
                        $"Atualização {serverVersion} disponível. Baixe e execute o MSI pelo console CICA.");
                else
                    AgentRuntimeStatus.Write("ready", "Último ciclo concluído com sucesso.");
                retryDelay = TimeSpan.FromMinutes(1);
            }
            catch (Exception error) when (WorkerFailurePolicy.Recover(error, stoppingToken))
            {
                nativeCycle.Reset();
                logger.LogWarning("CICA agent cycle failed with code {Code}", error.GetType().Name);
                string state = error switch
                {
                    AgentAuthorizationException => "authorization_error",
                    InvalidDataException or CryptographicException => "configuration_error",
                    _ => "temporary_error",
                };
                AgentRuntimeStatus.Write(state, Detail(error));
                await Task.Delay(retryDelay, stoppingToken);
                retryDelay = TimeSpan.FromMinutes(Math.Min(retryDelay.TotalMinutes * 2, 5));
                continue;
            }
            if (!nativeCycle.ContinueImmediately && !moreSources)
                await Task.Delay(NativeCollectionCycle.IdleDelay, stoppingToken);
        }
    }

    private static string Detail(Exception error) => error switch
    {
        AgentAuthorizationException => "Este agente foi recusado pela CICA. Verifique se foi revogado ou se o pareamento precisa ser refeito.",
        InvalidDataException => error.Message,
        CryptographicException => "A configuração local não pôde ser aberta neste computador. Execute o configurador novamente.",
        HttpRequestException => "Não foi possível alcançar o servidor CICA. O agente tentará novamente.",
        OperationCanceledException => "A comunicação com a CICA excedeu o tempo limite. O agente tentará novamente.",
        _ => "O ciclo não foi concluído. Consulte o Visualizador de Eventos e o arquivo de diagnóstico.",
    };

    private static async Task<AgentConfig> RenewCertificateIfNeeded(
        AgentConfig config, AgentClient client, CancellationToken token)
    {
        if (config.AuthenticationMode == AgentAuthentication.Hmac) return config;
        byte[] existingPfx = Convert.FromBase64String(config.CertificatePfxBase64);
        using var identity = X509CertificateLoader.LoadPkcs12(existingPfx, (string?)null,
            X509KeyStorageFlags.MachineKeySet | X509KeyStorageFlags.EphemeralKeySet);
        if (identity.NotAfter.ToUniversalTime() > DateTime.UtcNow.AddDays(30)) return config;
        using RSA key = identity.GetRSAPrivateKey()
            ?? throw new CryptographicException("O certificado do agente não possui chave RSA privada.");
        var request = new CertificateRequest(identity.SubjectName, key, HashAlgorithmName.SHA256,
            RSASignaturePadding.Pkcs1);
        string csr = PemEncoding.WriteString("CERTIFICATE REQUEST", request.CreateSigningRequest());
        using JsonDocument result = await client.PostAsync("api/agent/v2/certificate/renew", new { csr }, token);
        string certificatePem = result.RootElement.GetProperty("certificate").GetString()
            ?? throw new InvalidDataException("A CICA não retornou o certificado renovado.");
        using X509Certificate2 renewedPublic = X509Certificate2.CreateFromPem(certificatePem);
        using X509Certificate2 renewedIdentity = renewedPublic.CopyWithPrivateKey(key);
        AgentConfig renewed = config with
        {
            CertificatePfxBase64 = Convert.ToBase64String(renewedIdentity.Export(X509ContentType.Pkcs12)),
        };
        renewed.Save();
        AgentRuntimeStatus.Write("synchronizing", "Certificado do agente renovado localmente.");
        return renewed;
    }

    private static bool IsNewerVersion(string candidate, string installed) =>
        Version.TryParse(candidate, out Version? available)
        && Version.TryParse(installed, out Version? current)
        && available > current;
}
