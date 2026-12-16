using System.Data;
using System.Data.Odbc;
using System.Text.Json;

namespace Cica.Agent.Service;

// D-432: one queued source at a time, read twice and sent only if both reads are identical.
// D-476: announcing protocol 1.0.15 also brings the month settlements (own contract).
// D-500: announcing 1.0.16 also brings the notes posted in the month (own contract).
// D-531: the outcome tells NativeSourceBatch whether the next queued source may follow.
internal sealed class NativeSourceProcessor(AgentConfig config, AgentClient client)
{
    internal async Task<NativeSourceOutcome> RunOnce(CancellationToken token)
    {
        using JsonDocument response = await client.PostAsync("api/agent/v2/sources/next",
            new { version = NativeSourcePlan.ProtocolVersion }, token);
        var job = response.RootElement.GetProperty("job");
        if (job.ValueKind == JsonValueKind.Null) return NativeSourceOutcome.Idle;
        NativeSourcePlan plan;
        try { plan = new NativeSourcePlan(job); }
        catch (InvalidDataException)
        {
            await RejectUnreadable(job, token);
            return NativeSourceOutcome.Failed;
        }
        byte[] content;
        using var deadline = CancellationTokenSource.CreateLinkedTokenSource(token);
        deadline.CancelAfter(TimeSpan.FromMinutes(3));
        try
        {
            using var connection = new OdbcConnection(LocalOdbcConnection.Build(config.Dsn!,
                config.DatabaseUser, config.DatabasePassword, config.UseDsnAuthentication));
            connection.ConnectionTimeout = 20;
            await connection.OpenAsync(deadline.Token);
            byte[] first = await ReadSnapshot(connection, plan, deadline.Token);
            byte[] second = await ReadSnapshot(connection, plan, deadline.Token);
            if (!first.AsSpan().SequenceEqual(second))
            {
                await Fail(plan.Id, plan.Revision, plan.ContractHash, "source_changed", token);
                return NativeSourceOutcome.Failed;
            }
            content = second;
        }
        catch (OdbcException) { await Fail(plan.Id, plan.Revision, plan.ContractHash, "source_unavailable", token); return NativeSourceOutcome.Failed; }
        catch (InvalidDataException) { await Fail(plan.Id, plan.Revision, plan.ContractHash, "source_contract", token); return NativeSourceOutcome.Failed; }
        catch (OperationCanceledException) when (!token.IsCancellationRequested)
        { await Fail(plan.Id, plan.Revision, plan.ContractHash, "source_unavailable", token); return NativeSourceOutcome.Failed; }
        try
        {
            using JsonDocument _ = await client.PostAsync($"api/agent/v2/sources/{plan.Id}/complete", new {
                scope_revision = plan.Revision, contract_hash = plan.ContractHash,
                content_sha256 = NativeSourcePlan.Digest(content), content_base64 = content,
            }, token);
            return NativeSourceOutcome.Completed;
        }
        catch (HttpRequestException error) when (error.StatusCode == System.Net.HttpStatusCode.BadRequest)
        { await Fail(plan.Id, plan.Revision, plan.ContractHash, "source_contract", token); return NativeSourceOutcome.Failed; }
    }

    // A job this agent cannot honour is answered once, so it never loops on every cycle.
    private async Task RejectUnreadable(JsonElement job, CancellationToken token)
    {
        string? Text(string name) => job.ValueKind == JsonValueKind.Object && job.TryGetProperty(name, out var value)
            && value.ValueKind == JsonValueKind.String ? value.GetString() : null;
        string? id = Text("id");
        string? revision = Text("scope_revision");
        string? hash = Text("contract_hash");
        if (id is null || revision is null || hash is null || !Guid.TryParseExact(id, "D", out _)) return;
        await Fail(id, revision, hash, "source_contract", token);
    }

    private async Task Fail(string id, string revision, string hash, string code, CancellationToken token)
    {
        using JsonDocument _ = await client.PostAsync($"api/agent/v2/sources/{id}/failure", new {
            scope_revision = revision, contract_hash = hash, code,
        }, token);
    }

    internal static byte[] Serialize(NativeSourcePlan plan, IReadOnlyDictionary<string, List<Dictionary<string, object?>>> queries)
    {
        byte[] content = JsonSerializer.SerializeToUtf8Bytes(new {
            version = plan.SnapshotVersion, scope_revision = plan.Revision, kind = plan.Kind,
            coverage = plan.Manifest.GetProperty("coverage"), queries,
        });
        if (content.Length > NativeSourcePlan.MaxBytes) throw NativeSourcePlan.Invalid();
        return content;
    }

    private static async Task<byte[]> ReadSnapshot(OdbcConnection connection, NativeSourcePlan plan, CancellationToken token)
    {
        var queries = new Dictionary<string, List<Dictionary<string, object?>>>();
        foreach (string name in plan.Queries)
            queries[name] = await Rows(connection, plan, name, token);
        return Serialize(plan, queries);
    }

    private static async Task<List<Dictionary<string, object?>>> Rows(OdbcConnection connection, NativeSourcePlan plan, string name, CancellationToken token)
    {
        token.ThrowIfCancellationRequested();
        var spec = plan.Specification(name);
        var columns = spec.GetProperty("columns").EnumerateArray().ToArray();
        using var command = new OdbcCommand(plan.Query(name), connection) { CommandTimeout = 60 };
        foreach (object value in plan.Parameters(name))
        {
            var parameter = command.Parameters.Add("", value is DateTime ? OdbcType.Date : OdbcType.Int);
            parameter.Value = value;
        }
        using var reader = await command.ExecuteReaderAsync(token);
        if (reader.FieldCount != columns.Length) throw NativeSourcePlan.Invalid();
        var rows = new List<Dictionary<string, object?>>();
        int limit = spec.GetProperty("row_limit").GetInt32();
        while (await reader.ReadAsync(token))
        {
            token.ThrowIfCancellationRequested();
            if (rows.Count >= limit) throw NativeSourcePlan.Invalid();
            var row = new Dictionary<string, object?>();
            for (int i = 0; i < columns.Length; i++)
                row.Add(columns[i].GetProperty("name").GetString()!, NativeTitlePlan.ReadValue(reader.GetValue(i), columns[i]));
            rows.Add(row);
        }
        return rows;
    }
}
