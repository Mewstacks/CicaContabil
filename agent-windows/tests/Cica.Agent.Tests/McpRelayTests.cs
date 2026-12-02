using System.Net;
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;
using Cica.Agent.Service;
using Xunit;

namespace Cica.Agent.Tests;

/// Repasse do conector MCP no serviço .NET (D-447), sem rede nem Windows: transporte e processo
/// falsos, protocolo e regras reais.
public sealed class AgentSignatureV2Tests
{
    [Fact]
    public void MatchesTheVectorSharedWithTheHubAndThePythonAgent()
    {
        // Mesmo vetor de `tests/test_mcp_f3_security.py` e `dominio-mcp/tests/test_agent.py`.
        string signature = AgentSignatureV2.Sign(
            "segredo-de-teste", "post", "/api/agent/v2/mcp/claim",
            "7f1c9a52-0d7e-4b8a-9c3e-2a6f0b1d4e55", "1764600000", "nonce-de-teste-0123456789",
            Encoding.UTF8.GetBytes("""{"wait":10}"""));
        Assert.Equal("e6f7bfbebe994f6c9b27d302d2c6a9712b045156f3e56d0f409d7381c9a9df36", signature);
    }

    [Fact]
    public void NoncesFitTheHubFormatAndDoNotRepeat()
    {
        HashSet<string> seen = [];
        for (int i = 0; i < 200; i++)
        {
            string nonce = AgentSignatureV2.NewNonce();
            Assert.Matches("^[A-Za-z0-9_-]{16,64}$", nonce);
            Assert.True(seen.Add(nonce));
        }
    }
}

public sealed class McpRelayJobRunnerTests
{
    private const string Id = "0123456789abcdef0123456789abcdef";

    private static string Job(string id = Id, string extra = "") =>
        $$$"""{"job":{"contrato":1,"id":"{{{id}}}","ferramenta":"empresas","argumentos":{"ativas":true}{{{extra}}}}}""";

    private static byte[] Utf8(string text) => Encoding.UTF8.GetBytes(text);

    private sealed class FakeServer(string claimReply = """{"job":null}""", HttpStatusCode? claimStatus = null)
    {
        internal List<(string Path, JsonElement Body)> Calls { get; } = [];
        internal HttpStatusCode? ResultStatus { get; set; }

        internal Task<JsonDocument> Post(string path, object payload, CancellationToken token)
        {
            Calls.Add((path, JsonSerializer.SerializeToElement(payload)));
            if (path == McpRelayJobRunner.ClaimPath)
            {
                if (claimStatus is { } status) throw new HttpRequestException("x", null, status);
                return Task.FromResult(JsonDocument.Parse(claimReply));
            }
            if (ResultStatus is { } refused) throw new HttpRequestException("x", null, refused);
            return Task.FromResult(JsonDocument.Parse("""{"ok":true}"""));
        }

        internal JsonElement Envelope => Calls.Single(c => c.Path == McpRelayJobRunner.ResultPath)
            .Body.GetProperty("envelope");
    }

    private sealed class FakeExecutor(McpRelayRun run) : IMcpRelayExecutor
    {
        internal List<(IReadOnlyList<string> Arguments, byte[] Input, TimeSpan Limit)> Runs { get; } = [];

        public Task<McpRelayRun> RunAsync(
            IReadOnlyList<string> arguments, byte[] input, TimeSpan limit, int maxOutputBytes,
            CancellationToken token)
        {
            Runs.Add((arguments, input, limit));
            return Task.FromResult(run);
        }
    }

    private static FakeExecutor Output(string text, int exit = 0) =>
        new(new McpRelayRun(McpRelayRunStatus.Completed, Utf8(text), exit));

    [Fact]
    public async Task AsksWithTheWaitAndStaysIdleWithoutAJob()
    {
        FakeServer server = new();
        FakeExecutor executor = Output("");
        McpRelayPoll poll = await new McpRelayJobRunner(server.Post, executor).RunOnceAsync(25, default);
        Assert.Equal(McpRelayPoll.Idle, poll);
        Assert.Equal(25, server.Calls.Single().Body.GetProperty("wait").GetInt32());
        Assert.Empty(executor.Runs);
    }

    [Fact]
    public async Task TreatsNotFoundAsTheGatewayBeingOff()
    {
        FakeServer server = new(claimStatus: HttpStatusCode.NotFound);
        McpRelayPoll poll = await new McpRelayJobRunner(server.Post, Output("")).RunOnceAsync(25, default);
        Assert.Equal(McpRelayPoll.Disabled, poll);
    }

    [Fact]
    public async Task RunsTheFixedCommandWithTheJobAndDeliversTheEnvelope()
    {
        FakeServer server = new(Job());
        FakeExecutor executor = Output(
            "aviso qualquer\n" + $$$"""{"contrato":1,"id":"{{{Id}}}","ok":true,"resultado":{"empresas":[{"nome":"Ação"}]}}""" + "\n");
        McpRelayPoll poll = await new McpRelayJobRunner(server.Post, executor).RunOnceAsync(25, default);

        Assert.Equal(McpRelayPoll.Handled, poll);
        var run = executor.Runs.Single();
        Assert.Equal(["-I", "-m", "dominio_mcp", "relay-job"], run.Arguments);
        Assert.Equal(TimeSpan.FromSeconds(35), run.Limit);
        using JsonDocument sent = JsonDocument.Parse(run.Input);
        Assert.Equal("empresas", sent.RootElement.GetProperty("ferramenta").GetString());
        Assert.True(sent.RootElement.GetProperty("argumentos").GetProperty("ativas").GetBoolean());

        var result = server.Calls.Single(c => c.Path == McpRelayJobRunner.ResultPath).Body;
        Assert.Equal(Id, result.GetProperty("id").GetString());
        Assert.True(server.Envelope.GetProperty("ok").GetBoolean());
        Assert.Equal("Ação", server.Envelope.GetProperty("resultado").GetProperty("empresas")[0]
            .GetProperty("nome").GetString());
    }

    [Theory]
    [InlineData("")]
    [InlineData("nao e json")]
    [InlineData("""{"contrato":2,"id":"0123456789abcdef0123456789abcdef","ok":true,"resultado":{}}""")]
    [InlineData("""{"contrato":1,"id":"ffffffffffffffffffffffffffffffff","ok":true,"resultado":{}}""")]
    [InlineData("""{"contrato":1,"id":"0123456789abcdef0123456789abcdef","resultado":{}}""")]
    [InlineData("""{"contrato":1,"id":null,"ok":true,"resultado":{}}""")]
    [InlineData("[1,2]")]
    public async Task AnswersOutputOutsideTheContractWithALocalRefusal(string output)
    {
        FakeServer server = new(Job());
        await new McpRelayJobRunner(server.Post, Output(output)).RunOnceAsync(25, default);
        Assert.False(server.Envelope.GetProperty("ok").GetBoolean());
        Assert.Equal(Id, server.Envelope.GetProperty("id").GetString());
        Assert.Equal(1, server.Envelope.GetProperty("contrato").GetInt32());
        Assert.Equal("resposta_invalida", server.Envelope.GetProperty("erro").GetProperty("codigo").GetString());
    }

    [Fact]
    public async Task KeepsTheRelayRefusalCodeWhenItCouldNotReadTheId()
    {
        FakeServer server = new(Job());
        FakeExecutor executor = Output(
            """{"contrato":1,"id":null,"ok":false,"erro":{"codigo":"trabalho_invalido","mensagem":"x"}}""");
        await new McpRelayJobRunner(server.Post, executor).RunOnceAsync(25, default);
        Assert.Equal(Id, server.Envelope.GetProperty("id").GetString());
        Assert.Equal("trabalho_invalido", server.Envelope.GetProperty("erro").GetProperty("codigo").GetString());
    }

    [Theory]
    [InlineData("TimedOut", "tempo_esgotado")]
    [InlineData("OutputTooLarge", "resposta_grande_demais")]
    [InlineData("NotStarted", "repasse_indisponivel")]
    public async Task MapsProcessFailuresToRefusals(string status, string code)
    {
        FakeServer server = new(Job());
        FakeExecutor executor = new(new McpRelayRun(Enum.Parse<McpRelayRunStatus>(status), []));
        await new McpRelayJobRunner(server.Post, executor).RunOnceAsync(25, default);
        Assert.Equal(code, server.Envelope.GetProperty("erro").GetProperty("codigo").GetString());
        Assert.Equal(Id, server.Envelope.GetProperty("id").GetString());
    }

    [Theory]
    [InlineData("../../api/agent/v2/heartbeat")]
    [InlineData("curto")]
    [InlineData("id com espaco 123")]
    public async Task RefusesAJobWithoutAValidIdBeforeRunningAnything(string id)
    {
        FakeServer server = new(Job(id));
        FakeExecutor executor = Output("");
        await Assert.ThrowsAsync<InvalidDataException>(
            () => new McpRelayJobRunner(server.Post, executor).RunOnceAsync(25, default));
        Assert.Empty(executor.Runs);
        Assert.DoesNotContain(server.Calls, c => c.Path == McpRelayJobRunner.ResultPath);
    }

    [Fact]
    public async Task RefusesAnOversizedJobWithoutRunningIt()
    {
        string padding = $$$""","sobra":"{{{new string('x', McpRelayJobRunner.MaxJobBytes)}}}" """;
        FakeServer server = new(Job(extra: padding));
        FakeExecutor executor = Output("");
        await new McpRelayJobRunner(server.Post, executor).RunOnceAsync(25, default);
        Assert.Empty(executor.Runs);
        Assert.Equal("trabalho_grande_demais",
            server.Envelope.GetProperty("erro").GetProperty("codigo").GetString());
    }

    [Fact]
    public async Task AJobTheHubAlreadyClosedIsNotAnError()
    {
        FakeServer server = new(Job()) { ResultStatus = HttpStatusCode.Conflict };
        FakeExecutor executor = Output($$$"""{"contrato":1,"id":"{{{Id}}}","ok":true,"resultado":{}}""");
        Assert.Equal(McpRelayPoll.Handled,
            await new McpRelayJobRunner(server.Post, executor).RunOnceAsync(25, default));
    }

    [Fact]
    public async Task OtherResultFailuresStillSurface()
    {
        FakeServer server = new(Job()) { ResultStatus = HttpStatusCode.InternalServerError };
        FakeExecutor executor = Output($$$"""{"contrato":1,"id":"{{{Id}}}","ok":true,"resultado":{}}""");
        await Assert.ThrowsAsync<HttpRequestException>(
            () => new McpRelayJobRunner(server.Post, executor).RunOnceAsync(25, default));
    }

    [Fact]
    public async Task ThePackCheckRunsTheFixedCommandWithItsOwnLimit()
    {
        FakeExecutor executor = Output("", exit: 0);
        int? exit = await new McpRelayJobRunner(new FakeServer().Post, executor).CheckFreshnessAsync(default);
        Assert.Equal(0, exit);
        Assert.Equal(["-I", "-m", "dominio_mcp", "conferir-pack"], executor.Runs.Single().Arguments);
        Assert.Equal(TimeSpan.FromMinutes(10), executor.Runs.Single().Limit);
        Assert.Empty(executor.Runs.Single().Input);
    }

    [Fact]
    public void RefusalsFollowTheRelayEnvelope()
    {
        JsonNode refusal = McpRelayJobRunner.Refusal(Id, "tempo_esgotado", "m");
        Assert.Equal(
            $$$"""{"contrato":1,"id":"{{{Id}}}","ok":false,"erro":{"codigo":"tempo_esgotado","mensagem":"m"}}""",
            refusal.ToJsonString());
    }
}

public sealed class McpRelayPolicyTests
{
    [Fact]
    public void PausesOnlyWhenTheServerAnsweredTooFastOrIsOff()
    {
        Assert.Equal(TimeSpan.Zero, McpRelayPolicy.DelayAfter(McpRelayPoll.Handled, TimeSpan.Zero));
        Assert.Equal(TimeSpan.Zero, McpRelayPolicy.DelayAfter(McpRelayPoll.Idle, TimeSpan.FromSeconds(10)));
        Assert.Equal(TimeSpan.FromSeconds(5), McpRelayPolicy.DelayAfter(McpRelayPoll.Idle, TimeSpan.FromMilliseconds(50)));
        Assert.Equal(TimeSpan.FromMinutes(5), McpRelayPolicy.DelayAfter(McpRelayPoll.Disabled, TimeSpan.FromSeconds(10)));
    }

    [Fact]
    public void ErrorBackoffDoublesUpToFiveMinutes()
    {
        TimeSpan delay = McpRelayPolicy.FirstError;
        for (int i = 0; i < 20; i++) delay = McpRelayPolicy.NextError(delay);
        Assert.Equal(TimeSpan.FromMinutes(5), delay);
        Assert.Equal(TimeSpan.FromSeconds(10), McpRelayPolicy.NextError(McpRelayPolicy.FirstError));
    }
}

public sealed class McpRelayInstallationTests : IDisposable
{
    private readonly string root = Path.Combine(Path.GetTempPath(), "cica-mcp-" + Guid.NewGuid().ToString("N"));

    public void Dispose()
    {
        if (Directory.Exists(root)) Directory.Delete(root, recursive: true);
    }

    private string Install()
    {
        string python = McpRelayInstallation.PythonPath(Path.Combine(root, "agent"));
        Directory.CreateDirectory(Path.GetDirectoryName(python)!);
        File.WriteAllText(python, "");
        return python;
    }

    private void Publish(string dsn = "dominio")
    {
        string pack = Path.Combine(root, "data", "packs", dsn);
        Directory.CreateDirectory(pack);
        File.WriteAllText(Path.Combine(pack, "current.json"), "{}");
    }

    private McpRelayInstallation? Find() =>
        McpRelayInstallation.Find(Path.Combine(root, "agent"), Path.Combine(root, "data"));

    [Fact]
    public void NeedsThePythonAndAPublishedPack()
    {
        Assert.Null(Find());
        string python = Install();
        Assert.Null(Find());
        Directory.CreateDirectory(Path.Combine(root, "data", "packs", "vazio"));
        Assert.Null(Find());
        Publish();
        McpRelayInstallation? found = Find();
        Assert.NotNull(found);
        Assert.Equal(python, found.Python);
        Assert.Equal(Path.Combine(root, "data"), found.DataRoot);
    }

    [Fact]
    public void APackWithoutThePythonIsNotEnough()
    {
        Publish();
        Assert.Null(Find());
    }

    [Fact]
    public void ThePythonSitsNextToTheServiceFolder()
    {
        Assert.Equal(
            Path.Combine("C:\\Program Files\\CICA Agent", "McpRelay", "python", "python.exe"),
            McpRelayInstallation.PythonPath("C:\\Program Files\\CICA Agent"));
    }
}

/// O processo filho de verdade, com o shell do sistema no lugar do Python embutido.
public sealed class ProcessMcpRelayExecutorTests
{
    private static (string Executable, string[] Prefix) Shell() => OperatingSystem.IsWindows()
        ? (Path.Combine(Environment.SystemDirectory, "cmd.exe"), ["/d", "/c"])
        : ("/bin/sh", ["-c"]);

    private static Task<McpRelayRun> Run(
        string unix, string windows, byte[]? input = null, int seconds = 20, int max = 64 * 1024,
        IReadOnlyDictionary<string, string>? environment = null)
    {
        (string executable, string[] prefix) = Shell();
        string script = OperatingSystem.IsWindows() ? windows : unix;
        return new ProcessMcpRelayExecutor(executable, environment).RunAsync(
            [.. prefix, script], input ?? [], TimeSpan.FromSeconds(seconds), max, default);
    }

    [Fact]
    public async Task PassesTheJobOnStdinAndReturnsStdoutAsBytes()
    {
        // `sort` do Windows reescreve acento pela página de código; o acento só é conferido no Unix.
        string job = OperatingSystem.IsWindows() ? "{\"acao\":1}" : "{\"ação\":1}";
        McpRelayRun run = await Run("cat", "sort", Encoding.UTF8.GetBytes(job + "\n"));
        Assert.Equal(McpRelayRunStatus.Completed, run.Status);
        Assert.Equal(0, run.ExitCode);
        Assert.Equal(job, Encoding.UTF8.GetString(run.Output).Trim());
    }

    [Fact]
    public async Task KillsAProcessThatPassesTheLimit()
    {
        System.Diagnostics.Stopwatch clock = System.Diagnostics.Stopwatch.StartNew();
        McpRelayRun run = await Run("sleep 30", "ping -n 30 127.0.0.1 >nul", seconds: 1);
        Assert.Equal(McpRelayRunStatus.TimedOut, run.Status);
        Assert.True(clock.Elapsed < TimeSpan.FromSeconds(15), clock.Elapsed.ToString());
    }

    [Fact]
    public async Task StopsReadingPastTheOutputCap()
    {
        McpRelayRun run = await Run(
            "i=0; while [ $i -lt 4000 ]; do echo 0123456789012345678901234567890123456789; i=$((i+1)); done",
            "for /L %i in (1,1,4000) do @echo 0123456789012345678901234567890123456789",
            max: 8 * 1024);
        Assert.Equal(McpRelayRunStatus.OutputTooLarge, run.Status);
        Assert.Empty(run.Output);
    }

    [Fact]
    public async Task ReportsTheExitCodeAndTheExtraEnvironment()
    {
        McpRelayRun run = await Run(
            "printf %s \"$DOMINIO_MCP_HOME\"; exit 3", "echo %DOMINIO_MCP_HOME%& exit 3",
            environment: new Dictionary<string, string> { ["DOMINIO_MCP_HOME"] = "pasta-de-teste" });
        Assert.Equal(McpRelayRunStatus.Completed, run.Status);
        Assert.Equal(3, run.ExitCode);
        Assert.Equal("pasta-de-teste", Encoding.UTF8.GetString(run.Output).Trim());
    }

    [Fact]
    public async Task AMissingProgramIsNotStarted()
    {
        McpRelayRun run = await new ProcessMcpRelayExecutor(
            Path.Combine(Path.GetTempPath(), "nao-existe-" + Guid.NewGuid().ToString("N"), "python.exe"))
            .RunAsync(["-I"], [], TimeSpan.FromSeconds(1), 1024, default);
        Assert.Equal(McpRelayRunStatus.NotStarted, run.Status);
    }

    [Fact]
    public async Task ARelativeProgramIsNotStarted()
    {
        McpRelayRun run = await new ProcessMcpRelayExecutor("python.exe")
            .RunAsync(["-I"], [], TimeSpan.FromSeconds(1), 1024, default);
        Assert.Equal(McpRelayRunStatus.NotStarted, run.Status);
    }
}

/// O runner real contra o `dominio-mcp` embutido de verdade. Liga com `CICA_MCP_RELAY_PYTHON`
/// (o CI Windows aponta para `artifacts\mcp-relay\python\python.exe`); sem pack publicado, o
/// envelope tem de ser a recusa `pack_ausente` com o id do trabalho.
public sealed class EmbeddedRelayTests
{
    private sealed class RelayPythonFact : FactAttribute
    {
        public RelayPythonFact()
        {
            if (string.IsNullOrWhiteSpace(Environment.GetEnvironmentVariable("CICA_MCP_RELAY_PYTHON")))
                Skip = "Defina CICA_MCP_RELAY_PYTHON com o python.exe do repasse montado.";
        }
    }

    [RelayPythonFact]
    public async Task TheEmbeddedRelayAnswersWithTheJobId()
    {
        string python = Environment.GetEnvironmentVariable("CICA_MCP_RELAY_PYTHON")!;
        string home = Path.Combine(Path.GetTempPath(), "cica-mcp-home-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(home);
        try
        {
            const string id = "0123456789abcdef0123456789abcdef";
            List<(string Path, JsonElement Body)> calls = [];
            Task<JsonDocument> Post(string path, object payload, CancellationToken token)
            {
                calls.Add((path, JsonSerializer.SerializeToElement(payload)));
                return Task.FromResult(JsonDocument.Parse(path == McpRelayJobRunner.ClaimPath
                    ? "{\"job\":{\"contrato\":1,\"id\":\"" + id
                        + "\",\"ferramenta\":\"mapa_do_banco\",\"argumentos\":{}}}"
                    : """{"ok":true}"""));
            }
            McpRelayJobRunner runner = new(Post, new ProcessMcpRelayExecutor(
                python, new Dictionary<string, string> { ["DOMINIO_MCP_HOME"] = home }));
            Assert.Equal(McpRelayPoll.Handled, await runner.RunOnceAsync(1, default));
            JsonElement envelope = calls.Single(c => c.Path == McpRelayJobRunner.ResultPath).Body.GetProperty("envelope");
            Assert.Equal(id, envelope.GetProperty("id").GetString());
            Assert.False(envelope.GetProperty("ok").GetBoolean());
            Assert.Equal("pack_ausente", envelope.GetProperty("erro").GetProperty("codigo").GetString());
        }
        finally
        {
            Directory.Delete(home, recursive: true);
        }
    }
}
