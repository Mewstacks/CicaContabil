using System.Diagnostics;
using Microsoft.Extensions.Hosting;
using Microsoft.Extensions.Logging;

namespace Cica.Agent.Service;

/// Repasse do conector MCP (D-447): laço próprio, fora do ciclo de sincronização de 1 minuto,
/// para o trabalho chegar ao Domínio em segundos. Só pede trabalho com o Python embutido, o
/// Domínio Local configurado e um pack publicado pelo dono; uma falha aqui nunca derruba a
/// sincronização, e só o tipo da exceção vai ao log.
internal sealed class McpRelayWorker(ILogger<McpRelayWorker> logger) : BackgroundService
{
    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        TimeSpan errorDelay = McpRelayPolicy.FirstError;
        DateTime lastCheck = DateTime.MinValue;
        AgentClient? client = null;
        DateTime configStamp = default;
        bool announced = false;
        try
        {
            while (!stoppingToken.IsCancellationRequested)
            {
                try
                {
                    McpRelayInstallation? relay = McpRelayInstallation.Find(
                        McpRelayInstallation.DefaultInstallRoot, McpRelayInstallation.DefaultDataRoot);
                    if (relay is null || !File.Exists(AgentConfig.FilePath))
                    {
                        client?.Dispose();
                        client = null;
                        announced = false;
                        await Task.Delay(McpRelayPolicy.NotReady, stoppingToken);
                        continue;
                    }
                    DateTime stamp = File.GetLastWriteTimeUtc(AgentConfig.FilePath);
                    if (client is null || stamp != configStamp)
                    {
                        client?.Dispose();
                        client = null;
                        AgentConfig config = AgentConfig.Load();
                        config.Validate();
                        if (config.EffectiveSourceSystem != "dominio" || string.IsNullOrWhiteSpace(config.Dsn))
                        {
                            await Task.Delay(McpRelayPolicy.NotReady, stoppingToken);
                            continue;
                        }
                        client = new AgentClient(config);
                        configStamp = stamp;
                    }
                    if (!announced)
                    {
                        logger.LogInformation("CICA agent MCP relay is polling the office queue");
                        announced = true;
                    }

                    McpRelayJobRunner runner = new(client.PostV2Async, new ProcessMcpRelayExecutor(
                        relay.Python,
                        new Dictionary<string, string> { ["DOMINIO_MCP_HOME"] = relay.DataRoot }));
                    Stopwatch elapsed = Stopwatch.StartNew();
                    McpRelayPoll poll = await runner.RunOnceAsync(McpRelayPolicy.WaitSeconds, stoppingToken);
                    errorDelay = McpRelayPolicy.FirstError;
                    if (poll == McpRelayPoll.Handled)
                        logger.LogInformation("CICA agent MCP relay delivered a job");
                    else if (DateTime.UtcNow - lastCheck >= McpRelayPolicy.CheckEvery)
                    {
                        lastCheck = DateTime.UtcNow;
                        int? exit = await runner.CheckFreshnessAsync(stoppingToken);
                        if (exit != 0)
                            logger.LogWarning(
                                "CICA agent MCP pack check ended with code {Code}", exit?.ToString() ?? "timeout");
                    }
                    TimeSpan pause = McpRelayPolicy.DelayAfter(poll, elapsed.Elapsed);
                    if (pause > TimeSpan.Zero) await Task.Delay(pause, stoppingToken);
                }
                catch (OperationCanceledException) when (stoppingToken.IsCancellationRequested)
                {
                    break;
                }
                catch (AgentAuthorizationException)
                {
                    logger.LogWarning("CICA agent MCP relay was refused by the server");
                    await Task.Delay(McpRelayPolicy.Refused, stoppingToken);
                }
                catch (Exception error)
                {
                    logger.LogWarning("CICA agent MCP relay failed with code {Code}", error.GetType().Name);
                    await Task.Delay(errorDelay, stoppingToken);
                    errorDelay = McpRelayPolicy.NextError(errorDelay);
                }
            }
        }
        catch (OperationCanceledException) when (stoppingToken.IsCancellationRequested)
        {
            // Parada do serviço durante uma espera.
        }
        finally
        {
            client?.Dispose();
        }
    }
}
