using System.Globalization;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;

namespace Cica.Agent.Service;

// D-432: closing-month sources (imported statement, title position) read from the Domínio.
// Same discipline as the ledger and title families: hashed SQL, scope revision, strict types.
internal sealed class NativeSourcePlan
{
    internal const string Version = "dominio-sources-snapshot-v1";
    internal const string ProtocolVersion = "1.0.14";
    internal const int MaxBytes = 6_000_000;
    internal static readonly string[] StatementQueries = ["statement_headers", "statement_items"];
    internal static readonly string[] PositionQueries = [
        "receivable_installments", "receivable_payments", "receivable_notes", "receivable_parties",
        "payable_installments", "payable_payments", "payable_notes", "payable_parties",
    ];
    internal string Id { get; }
    internal string Revision { get; }
    internal string ContractHash { get; }
    internal string Kind { get; }
    internal JsonElement Manifest { get; }
    private int Company { get; }
    private DateTime Start { get; }
    private DateTime End { get; }
    private DateTime Cut { get; }
    internal string[] Queries => Kind == "statement" ? StatementQueries : PositionQueries;

    private static byte[] Resource(string name)
    {
        using Stream input = typeof(NativeSourcePlan).Assembly.GetManifestResourceStream("Cica.Sources." + name)
            ?? throw Invalid();
        using var output = new MemoryStream();
        input.CopyTo(output);
        return output.ToArray();
    }
    internal static string Digest(byte[] bytes) => Convert.ToHexStringLower(SHA256.HashData(bytes));
    internal static string LocalContractHash => Digest(Resource("manifest.json"));
    internal static InvalidDataException Invalid() => new("Fonte do Domínio fora do contrato; confira a coleta no CICA.");

    internal static void SelfVerify()
    {
        using JsonDocument document = JsonDocument.Parse(Resource("manifest.json"));
        var root = document.RootElement;
        if (root.GetProperty("version").GetString() != Version || root.GetProperty("maximum_bytes").GetInt32() != MaxBytes)
            throw Invalid();
        var kinds = root.GetProperty("kinds");
        if (!kinds.GetProperty("statement").EnumerateArray().Select(e => e.GetString()).SequenceEqual(StatementQueries)
            || !kinds.GetProperty("title_position").EnumerateArray().Select(e => e.GetString()).SequenceEqual(PositionQueries)
            || kinds.EnumerateObject().Count() != 2) throw Invalid();
        var queries = root.GetProperty("queries");
        if (queries.EnumerateObject().Count() != StatementQueries.Length + PositionQueries.Length) throw Invalid();
        foreach (string name in StatementQueries.Concat(PositionQueries))
        {
            var spec = queries.GetProperty(name);
            byte[] sql = Resource(name + ".sql");
            int limit = spec.GetProperty("row_limit").GetInt32();
            if (spec.GetProperty("file").GetString() != name + ".sql"
                || spec.GetProperty("sha256").GetString() != Digest(sql)
                || Encoding.UTF8.GetString(sql).Contains(';')
                || sql.Count(b => b == (byte)'?') != spec.GetProperty("parameters").GetArrayLength()
                || limit < 1 || limit > 50_000
                || spec.GetProperty("columns").GetArrayLength() == 0)
                throw Invalid();
        }
    }

    private static void Fields(JsonElement value, params string[] fields)
    {
        if (value.ValueKind != JsonValueKind.Object) throw Invalid();
        var names = value.EnumerateObject().Select(p => p.Name).ToArray();
        if (names.Length != fields.Length || names.Distinct().Count() != names.Length
            || names.Any(n => !fields.Contains(n))) throw Invalid();
    }

    private static DateTime Month(JsonElement value)
    {
        string? text = value.ValueKind == JsonValueKind.String ? value.GetString() : null;
        if (!DateTime.TryParseExact(text, "yyyy-MM-dd", CultureInfo.InvariantCulture, DateTimeStyles.None, out var day)
            || day.Day != 1 || day < new DateTime(2026, 1, 1) || day > new DateTime(2099, 12, 1)
            || day.ToString("yyyy-MM-dd", CultureInfo.InvariantCulture) != text) throw Invalid();
        return day;
    }

    internal NativeSourcePlan(JsonElement job)
    {
        try
        {
            SelfVerify();
            Fields(job, "id", "version", "contract_hash", "scope_revision", "scope");
            if (job.GetProperty("version").GetString() != Version
                || job.GetProperty("contract_hash").GetString() != LocalContractHash) throw Invalid();
            Id = job.GetProperty("id").GetString() ?? throw Invalid();
            if (!Guid.TryParseExact(Id, "D", out _) || Id != Id.ToLowerInvariant()) throw Invalid();
            Revision = job.GetProperty("scope_revision").GetString() ?? throw Invalid();
            ContractHash = LocalContractHash;
            var scope = job.GetProperty("scope");
            Kind = scope.GetProperty("kind").GetString() ?? throw Invalid();
            var expected = new SortedDictionary<string, object>(StringComparer.Ordinal) { ["kind"] = Kind };
            if (Kind == "statement")
            {
                Fields(scope, "capture_id", "company_code", "kind", "period_start", "period_end_exclusive");
                Start = Month(scope.GetProperty("period_start"));
                End = Month(scope.GetProperty("period_end_exclusive"));
                if (End != Start.AddMonths(1)) throw Invalid();
                expected["period_start"] = Start.ToString("yyyy-MM-dd", CultureInfo.InvariantCulture);
                expected["period_end_exclusive"] = End.ToString("yyyy-MM-dd", CultureInfo.InvariantCulture);
            }
            else if (Kind == "title_position")
            {
                Fields(scope, "capture_id", "company_code", "kind", "cut_exclusive");
                Cut = Month(scope.GetProperty("cut_exclusive"));
                expected["cut_exclusive"] = Cut.ToString("yyyy-MM-dd", CultureInfo.InvariantCulture);
            }
            else throw Invalid();
            if (scope.GetProperty("capture_id").GetString() != Id) throw Invalid();
            var company = scope.GetProperty("company_code");
            if (company.ValueKind != JsonValueKind.Number || !company.TryGetInt32(out int companyCode)
                || companyCode <= 0 || company.GetRawText() != companyCode.ToString(CultureInfo.InvariantCulture)) throw Invalid();
            Company = companyCode;
            expected["capture_id"] = Id;
            expected["company_code"] = Company;
            if (Revision != Digest(JsonSerializer.SerializeToUtf8Bytes(expected))) throw Invalid();
            using JsonDocument manifest = JsonDocument.Parse(Resource("manifest.json"));
            Manifest = manifest.RootElement.Clone();
        }
        catch (Exception error) when (error is KeyNotFoundException or InvalidOperationException or FormatException or OverflowException or JsonException)
        { throw Invalid(); }
    }

    internal JsonElement Specification(string name) => Manifest.GetProperty("queries").GetProperty(name);
    internal string Query(string name) => Encoding.UTF8.GetString(Resource(name + ".sql"));
    internal object[] Parameters(string name) => Specification(name).GetProperty("parameters")
        .EnumerateArray().Select(p => p.GetString() switch {
            "company" => (object)Company,
            "start" when Kind == "statement" => Start,
            "end" when Kind == "statement" => End,
            "cut" when Kind == "title_position" => Cut,
            _ => throw Invalid(),
        }).ToArray();
}
