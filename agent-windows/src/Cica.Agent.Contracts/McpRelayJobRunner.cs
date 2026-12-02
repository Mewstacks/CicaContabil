using System.Diagnostics;
using System.Net;
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Cica.Agent.Service;

/// Resultado de uma consulta à fila do MCP.
internal enum McpRelayPoll
{
    /// O gateway respondeu 404: desligado no servidor.
    Disabled,
    /// Nenhum trabalho no prazo do long-poll.
    Idle,
    /// Havia um trabalho e o envelope foi entregue (ou o Hub já o tinha expirado).
    Handled,
}

internal enum McpRelayRunStatus { Completed, TimedOut, OutputTooLarge, NotStarted }

internal sealed record McpRelayRun(McpRelayRunStatus Status, byte[] Output, int ExitCode = 0);

/// Roda o `dominio-mcp` embutido com argumentos fixos. A nuvem nunca escolhe o programa nem os
/// argumentos: só o conteúdo do stdin, que o `relay-job` valida de novo.
internal interface IMcpRelayExecutor
{
    Task<McpRelayRun> RunAsync(
        IReadOnlyList<string> arguments, byte[] input, TimeSpan limit, int maxOutputBytes,
        CancellationToken token);
}

/// Repasse do conector MCP (D-332, D-442, D-447), sem nada de Windows: pede um trabalho ao Hub,
/// confere o `id`, entrega o JSON ao `dominio-mcp relay-job` num processo filho, confere o
/// envelope e devolve. Qualquer desvio vira recusa local com o `id` certo, para o Hub não esperar
/// a expiração.
internal sealed class McpRelayJobRunner(PostJson post, IMcpRelayExecutor executor)
{
    internal const string ClaimPath = "api/agent/v2/mcp/claim";
    internal const string ResultPath = "api/agent/v2/mcp/result";
    internal const int Contract = 1;
    // Mesmos tetos do `relay-job` (`MAX_JOB_BYTES`) e folga sobre o `MAX_RESULT_BYTES` de 16 KB.
    internal const int MaxJobBytes = 32 * 1024;
    internal const int MaxOutputBytes = 64 * 1024;
    // O Hub espera 40 s pela resposta e o Domínio tem 30 s por consulta.
    internal static readonly TimeSpan JobLimit = TimeSpan.FromSeconds(35);
    internal static readonly TimeSpan CheckLimit = TimeSpan.FromMinutes(10);
    // `-I`: sem variáveis PYTHON*, sem site do usuário e sem a pasta atual no caminho.
    internal static readonly string[] RelayArguments = ["-I", "-m", "dominio_mcp", "relay-job"];
    internal static readonly string[] CheckArguments = ["-I", "-m", "dominio_mcp", "conferir-pack"];
    private static readonly Regex JobId = new("^[A-Za-z0-9_-]{8,64}$", RegexOptions.CultureInvariant);

    internal async Task<McpRelayPoll> RunOnceAsync(int waitSeconds, CancellationToken token)
    {
        JsonDocument reply;
        try
        {
            reply = await post(ClaimPath, new { wait = waitSeconds }, token);
        }
        catch (HttpRequestException error) when (error.StatusCode == HttpStatusCode.NotFound)
        {
            return McpRelayPoll.Disabled;
        }

        using (reply)
        {
            if (!reply.RootElement.TryGetProperty("job", out JsonElement job)
                || job.ValueKind != JsonValueKind.Object)
                return McpRelayPoll.Idle;
            // O id volta numa URL e no envelope: só o formato do contrato. Sem id legível não há a
            // quem responder, e o Hub expira o trabalho sozinho.
            if (!job.TryGetProperty("id", out JsonElement idElement)
                || idElement.ValueKind != JsonValueKind.String
                || idElement.GetString() is not { } id
                || !JobId.IsMatch(id))
                throw new InvalidDataException("Trabalho do MCP sem id válido.");

            byte[] input = Encoding.UTF8.GetBytes(job.GetRawText());
            JsonNode envelope = input.Length > MaxJobBytes
                ? Refusal(id, "trabalho_grande_demais", "o trabalho passa do teto do agente")
                : await Execute(id, input, token);
            try
            {
                using JsonDocument _ = await post(ResultPath, new { id, envelope }, token);
            }
            catch (HttpRequestException error) when (error.StatusCode == HttpStatusCode.Conflict)
            {
                // O Hub já expirou ou encerrou o trabalho: não há o que repetir.
            }
            return McpRelayPoll.Handled;
        }
    }

    /// Verificação completa do frescor do pack (D-443), fora de qualquer chamada. Devolve o código
    /// de saída, ou nulo quando não terminou no prazo.
    internal async Task<int?> CheckFreshnessAsync(CancellationToken token)
    {
        McpRelayRun run = await executor.RunAsync(CheckArguments, [], CheckLimit, MaxOutputBytes, token);
        return run.Status is McpRelayRunStatus.Completed or McpRelayRunStatus.OutputTooLarge
            ? run.ExitCode
            : null;
    }

    private async Task<JsonNode> Execute(string id, byte[] input, CancellationToken token)
    {
        McpRelayRun run = await executor.RunAsync(RelayArguments, input, JobLimit, MaxOutputBytes, token);
        return run.Status switch
        {
            McpRelayRunStatus.TimedOut =>
                Refusal(id, "tempo_esgotado", "o repasse passou do prazo do agente"),
            McpRelayRunStatus.OutputTooLarge =>
                Refusal(id, "resposta_grande_demais", "a resposta passou do teto do agente"),
            McpRelayRunStatus.NotStarted =>
                Refusal(id, "repasse_indisponivel", "o dominio-mcp embutido nao iniciou"),
            _ => ParseEnvelope(id, run.Output)
                ?? Refusal(id, "resposta_invalida", "o dominio-mcp devolveu algo fora do contrato"),
        };
    }

    /// A última linha não vazia da saída tem de ser o envelope deste trabalho. Uma recusa sem `id`
    /// (o `relay-job` não conseguiu ler o trabalho) recebe o `id` que o agente já conferiu.
    internal static JsonNode? ParseEnvelope(string id, byte[] output)
    {
        string text;
        try
        {
            text = new UTF8Encoding(false, true).GetString(output);
        }
        catch (DecoderFallbackException)
        {
            return null;
        }
        string? line = text.Split('\n')
            .Select(part => part.Trim())
            .LastOrDefault(part => part.Length > 0);
        if (line is null) return null;
        JsonNode? node;
        try
        {
            node = JsonNode.Parse(line);
        }
        catch (JsonException)
        {
            return null;
        }
        if (node is not JsonObject envelope
            || envelope["contrato"] is not JsonValue contract
            || !contract.TryGetValue(out int number) || number != Contract
            || envelope["ok"] is not JsonValue okValue
            || !okValue.TryGetValue(out bool ok))
            return null;
        JsonNode? idNode = envelope["id"];
        if (idNode is null && !ok)
        {
            envelope["id"] = id;
            return envelope;
        }
        return idNode is JsonValue value && value.TryGetValue(out string? received)
            && string.Equals(received, id, StringComparison.Ordinal)
            ? envelope
            : null;
    }

    internal static JsonNode Refusal(string id, string code, string message) => new JsonObject
    {
        ["contrato"] = Contract,
        ["id"] = id,
        ["ok"] = false,
        ["erro"] = new JsonObject { ["codigo"] = code, ["mensagem"] = message },
    };
}

/// Espera entre consultas: o Hub já segura o long-poll, então o laço só pausa quando a resposta
/// volta rápido demais (fila desligada no escritório, por exemplo) ou quando algo falha.
internal static class McpRelayPolicy
{
    internal const int WaitSeconds = 25;
    internal static readonly TimeSpan CheckEvery = TimeSpan.FromHours(1);
    internal static readonly TimeSpan NotReady = TimeSpan.FromMinutes(1);
    internal static readonly TimeSpan GatewayOff = TimeSpan.FromMinutes(5);
    internal static readonly TimeSpan Refused = TimeSpan.FromMinutes(5);
    internal static readonly TimeSpan FirstError = TimeSpan.FromSeconds(5);
    internal static readonly TimeSpan MaxError = TimeSpan.FromMinutes(5);
    private static readonly TimeSpan QuickReply = TimeSpan.FromSeconds(2);
    private static readonly TimeSpan QuickPause = TimeSpan.FromSeconds(5);

    internal static TimeSpan DelayAfter(McpRelayPoll poll, TimeSpan elapsed) => poll switch
    {
        McpRelayPoll.Disabled => GatewayOff,
        McpRelayPoll.Idle when elapsed < QuickReply => QuickPause,
        _ => TimeSpan.Zero,
    };

    internal static TimeSpan NextError(TimeSpan current) =>
        TimeSpan.FromTicks(Math.Min(current.Ticks * 2, MaxError.Ticks));
}

/// Onde o repasse mora e quando ele pode pedir trabalho (D-447): Python embutido instalado e um
/// pack publicado pelo dono (`build-pack` com aceite por tabela). Sem os dois, nem consulta a fila.
internal sealed record McpRelayInstallation(string Python, string DataRoot)
{
    internal static string DefaultInstallRoot =>
        Path.GetFullPath(Path.Combine(AppContext.BaseDirectory, ".."));

    internal static string DefaultDataRoot => Path.Combine(
        Environment.GetFolderPath(Environment.SpecialFolder.CommonApplicationData),
        "HubContador", "dominio-mcp");

    internal static string PythonPath(string installRoot) =>
        Path.Combine(installRoot, "McpRelay", "python", "python.exe");

    internal static McpRelayInstallation? Find(string installRoot, string dataRoot)
    {
        string python = PythonPath(installRoot);
        return File.Exists(python) && HasPublishedPack(dataRoot)
            ? new McpRelayInstallation(python, dataRoot)
            : null;
    }

    internal static bool HasPublishedPack(string dataRoot)
    {
        string packs = Path.Combine(dataRoot, "packs");
        return Directory.Exists(packs) && Directory.EnumerateDirectories(packs)
            .Any(directory => File.Exists(Path.Combine(directory, "current.json")));
    }
}

/// Processo filho com prazo e teto de saída. A saída de erro fica com o pai (o serviço não tem
/// console); o stdout é lido em bytes, sem depender da página de código do Windows.
internal sealed class ProcessMcpRelayExecutor(
    string executable, IReadOnlyDictionary<string, string>? environment = null) : IMcpRelayExecutor
{
    public async Task<McpRelayRun> RunAsync(
        IReadOnlyList<string> arguments, byte[] input, TimeSpan limit, int maxOutputBytes,
        CancellationToken token)
    {
        if (!Path.IsPathFullyQualified(executable) || !File.Exists(executable))
            return new McpRelayRun(McpRelayRunStatus.NotStarted, []);
        ProcessStartInfo start = new(executable)
        {
            RedirectStandardInput = true,
            RedirectStandardOutput = true,
            RedirectStandardError = false,
            UseShellExecute = false,
            CreateNoWindow = true,
            WorkingDirectory = Path.GetDirectoryName(executable)!,
        };
        foreach (string argument in arguments) start.ArgumentList.Add(argument);
        if (environment is not null)
            foreach ((string name, string value) in environment) start.Environment[name] = value;

        Process? process;
        try
        {
            process = Process.Start(start);
        }
        catch (System.ComponentModel.Win32Exception)
        {
            return new McpRelayRun(McpRelayRunStatus.NotStarted, []);
        }
        if (process is null) return new McpRelayRun(McpRelayRunStatus.NotStarted, []);

        using (process)
        {
            using CancellationTokenSource deadline = CancellationTokenSource.CreateLinkedTokenSource(token);
            // No Windows a leitura de pipe anônimo não atende ao cancelamento: matar o processo é o
            // que fecha o pipe e solta a leitura.
            using CancellationTokenRegistration killer = deadline.Token.Register(() => Kill(process));
            deadline.CancelAfter(limit);
            try
            {
                try
                {
                    await process.StandardInput.BaseStream.WriteAsync(input, deadline.Token);
                    await process.StandardInput.BaseStream.FlushAsync(deadline.Token);
                }
                catch (IOException)
                {
                    // O filho fechou o stdin antes de ler tudo; o que ele escreveu ainda vale.
                }
                finally
                {
                    process.StandardInput.Close();
                }

                using MemoryStream output = new();
                byte[] buffer = new byte[8192];
                Stream stdout = process.StandardOutput.BaseStream;
                int read;
                while ((read = await stdout.ReadAsync(buffer, deadline.Token)) > 0)
                {
                    if (output.Length + read > maxOutputBytes)
                    {
                        Kill(process);
                        return new McpRelayRun(McpRelayRunStatus.OutputTooLarge, []);
                    }
                    output.Write(buffer, 0, read);
                }
                await process.WaitForExitAsync(deadline.Token);
                deadline.Token.ThrowIfCancellationRequested();
                return new McpRelayRun(McpRelayRunStatus.Completed, output.ToArray(), process.ExitCode);
            }
            catch (Exception error) when (
                !token.IsCancellationRequested && deadline.IsCancellationRequested
                && error is OperationCanceledException or IOException or ObjectDisposedException)
            {
                return new McpRelayRun(McpRelayRunStatus.TimedOut, []);
            }
            finally
            {
                Kill(process);
            }
        }
    }

    private static void Kill(Process process)
    {
        try
        {
            if (!process.HasExited) process.Kill(entireProcessTree: true);
        }
        catch (InvalidOperationException)
        {
            // Já terminou entre a pergunta e o pedido.
        }
    }
}
