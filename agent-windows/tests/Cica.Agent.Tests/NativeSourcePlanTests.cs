using System.Text.Json;
using Xunit;

namespace Cica.Agent.Service;

public class NativeSourcePlanTests
{
    private const string Capture = "11111111-1111-1111-1111-111111111111";
    private static SortedDictionary<string, object> Statement() => new(StringComparer.Ordinal) {
        ["capture_id"] = Capture, ["company_code"] = 37, ["kind"] = "statement",
        ["period_start"] = "2026-10-01", ["period_end_exclusive"] = "2026-11-01",
    };
    private static SortedDictionary<string, object> Position() => new(StringComparer.Ordinal) {
        ["capture_id"] = Capture, ["company_code"] = 37, ["kind"] = "title_position", ["cut_exclusive"] = "2026-10-01",
    };
    private static SortedDictionary<string, object> Settlements() => new(StringComparer.Ordinal) {
        ["capture_id"] = Capture, ["company_code"] = 37, ["kind"] = "settlements",
        ["period_start"] = "2026-10-01", ["period_end_exclusive"] = "2026-11-01",
    };
    private static SortedDictionary<string, object> Notes() => new(StringComparer.Ordinal) {
        ["capture_id"] = Capture, ["company_code"] = 37, ["kind"] = "issued_notes",
        ["period_start"] = "2026-10-01", ["period_end_exclusive"] = "2026-11-01",
    };
    private static JsonElement Job(SortedDictionary<string, object> scope, string? revision = null, string? hash = null,
        string? version = null) =>
        JsonSerializer.SerializeToElement(new {
            id = Capture, version = version ?? NativeSourcePlan.Version,
            contract_hash = hash ?? (version switch {
                NativeSourcePlan.SettlementsVersion => NativeSourcePlan.SettlementsContractHash,
                NativeSourcePlan.NotesVersion => NativeSourcePlan.NotesContractHash,
                _ => NativeSourcePlan.LocalContractHash,
            }),
            scope_revision = revision ?? NativeSourcePlan.Digest(JsonSerializer.SerializeToUtf8Bytes(scope)), scope,
        });

    [Fact]
    public void ManifestAndEmbeddedSqlVerify() => NativeSourcePlan.SelfVerify();

    [Fact]
    public void StatementScopeMatchesPythonHashAndBindsCompanyAndMonth()
    {
        var plan = new NativeSourcePlan(Job(Statement()));
        Assert.Equal("statement", plan.Kind);
        Assert.Equal("00f6080a4bb08eda68e6b7b8cfca3998e304be6137323f814a7e5b837f130567", plan.Revision);
        Assert.Equal(NativeSourcePlan.StatementQueries, plan.Queries);
        foreach (string query in plan.Queries)
        {
            var values = plan.Parameters(query);
            Assert.Equal(plan.Query(query).Count(c => c == '?'), values.Length);
            Assert.Equal(new object[] { 37, new DateTime(2026, 10, 1), new DateTime(2026, 11, 1) }, values);
        }
    }

    [Fact]
    public void PositionScopeMatchesPythonHashAndBindsOnlyCompanyAndCut()
    {
        var plan = new NativeSourcePlan(Job(Position()));
        Assert.Equal("title_position", plan.Kind);
        Assert.Equal("0e169d37f93bcdecb74a97d44ea1da8df4149d8cbf1c208b48233fc66e3db4f7", plan.Revision);
        Assert.Equal(NativeSourcePlan.PositionQueries, plan.Queries);
        foreach (string query in plan.Queries)
        {
            var values = plan.Parameters(query);
            Assert.Equal(plan.Query(query).Count(c => c == '?'), values.Length);
            Assert.Equal(37, values[0]);
            Assert.All(values.Skip(1), value => Assert.Equal(new DateTime(2026, 10, 1), value));
        }
    }

    [Fact]
    public void TamperedRevisionContractOrScopeIsRefused()
    {
        Assert.Throws<InvalidDataException>(() => new NativeSourcePlan(Job(Statement(), revision: new string('0', 64))));
        Assert.Throws<InvalidDataException>(() => new NativeSourcePlan(Job(Statement(), hash: new string('0', 64))));
        var wrongMonth = Statement(); wrongMonth["period_end_exclusive"] = "2026-12-01";
        Assert.Throws<InvalidDataException>(() => new NativeSourcePlan(Job(wrongMonth)));
        var midMonth = Position(); midMonth["cut_exclusive"] = "2026-10-15";
        Assert.Throws<InvalidDataException>(() => new NativeSourcePlan(Job(midMonth)));
        var extra = Position(); extra["period_start"] = "2026-10-01";
        Assert.Throws<InvalidDataException>(() => new NativeSourcePlan(Job(extra)));
        var unknown = Position(); unknown["kind"] = "payroll";
        Assert.Throws<InvalidDataException>(() => new NativeSourcePlan(Job(unknown)));
    }

    [Fact]
    public void QueriesOnlyRead()
    {
        var plan = new NativeSourcePlan(Job(Position()));
        var settlements = new NativeSourcePlan(Job(Settlements(), version: NativeSourcePlan.SettlementsVersion));
        foreach (var (current, query) in NativeSourcePlan.StatementQueries.Concat(NativeSourcePlan.PositionQueries)
            .Select(q => (plan, q)).Concat(NativeSourcePlan.SettlementQueries.Select(q => (settlements, q)))
            .Concat(NativeSourcePlan.NoteQueries.Select(q => (new NativeSourcePlan(Job(Notes(), version: NativeSourcePlan.NotesVersion)), q))))
        {
            string sql = current.Query(query).ToUpperInvariant();
            Assert.Matches(@"^(WITH|SELECT)\b", sql.TrimStart());
            Assert.DoesNotMatch(@"\b(INSERT|UPDATE|DELETE|MERGE|DROP|ALTER|CREATE|CALL|EXEC)\b", sql);
        }
    }

    [Fact]
    public void SettlementsUseTheirOwnContractAndBindCompanyAndMonth()
    {
        var plan = new NativeSourcePlan(Job(Settlements(), version: NativeSourcePlan.SettlementsVersion));
        Assert.Equal("settlements", plan.Kind);
        Assert.Equal(NativeSourcePlan.SettlementsVersion, plan.SnapshotVersion);
        Assert.Equal(NativeSourcePlan.SettlementsContractHash, plan.ContractHash);
        Assert.NotEqual(NativeSourcePlan.LocalContractHash, plan.ContractHash);
        Assert.Equal("df2de8597ff1d44196d458a088ca858666230a7da619e76cbe0655627f4d3d81", plan.Revision);
        Assert.Equal(NativeSourcePlan.SettlementQueries, plan.Queries);
        foreach (string query in plan.Queries)
        {
            Assert.Contains("PAG P", plan.Query(query).ToUpperInvariant());
            Assert.Equal(new object[] { 37, new DateTime(2026, 10, 1), new DateTime(2026, 11, 1) }, plan.Parameters(query));
        }
    }

    [Fact]
    public void SettlementsScopeNeverRunsUnderTheSourcesContractOrTheReverse()
    {
        Assert.Throws<InvalidDataException>(() => new NativeSourcePlan(Job(Settlements())));
        Assert.Throws<InvalidDataException>(() => new NativeSourcePlan(Job(Statement(), version: NativeSourcePlan.SettlementsVersion)));
        Assert.Throws<InvalidDataException>(() => new NativeSourcePlan(Job(Settlements(), version: NativeSourcePlan.SettlementsVersion,
            hash: NativeSourcePlan.LocalContractHash)));
        Assert.Throws<InvalidDataException>(() => new NativeSourcePlan(Job(Settlements(), version: "dominio-settlements-snapshot-v2")));
        var wrongMonth = Settlements(); wrongMonth["period_end_exclusive"] = "2026-12-01";
        Assert.Throws<InvalidDataException>(() => new NativeSourcePlan(Job(wrongMonth, version: NativeSourcePlan.SettlementsVersion)));
    }

    [Fact]
    public void NotesUseTheirOwnContractAndBindCompanyAndMonth()
    {
        Assert.Equal("1.0.16", NativeSourcePlan.ProtocolVersion);
        var plan = new NativeSourcePlan(Job(Notes(), version: NativeSourcePlan.NotesVersion));
        Assert.Equal("issued_notes", plan.Kind);
        Assert.Equal(NativeSourcePlan.NotesVersion, plan.SnapshotVersion);
        Assert.Equal(NativeSourcePlan.NotesContractHash, plan.ContractHash);
        Assert.NotEqual(NativeSourcePlan.SettlementsContractHash, plan.ContractHash);
        Assert.Equal(NativeSourcePlan.NoteQueries, plan.Queries);
        foreach (string query in plan.Queries)
        {
            Assert.Contains("PAR I", plan.Query(query).ToUpperInvariant());
            Assert.Equal(new object[] { 37, new DateTime(2026, 10, 1), new DateTime(2026, 11, 1) }, plan.Parameters(query));
        }
    }

    [Fact]
    public void NotesScopeNeverRunsUnderAnotherContractOrTheReverse()
    {
        Assert.Throws<InvalidDataException>(() => new NativeSourcePlan(Job(Notes())));
        Assert.Throws<InvalidDataException>(() => new NativeSourcePlan(Job(Notes(), version: NativeSourcePlan.SettlementsVersion)));
        Assert.Throws<InvalidDataException>(() => new NativeSourcePlan(Job(Settlements(), version: NativeSourcePlan.NotesVersion)));
        Assert.Throws<InvalidDataException>(() => new NativeSourcePlan(Job(Notes(), version: NativeSourcePlan.NotesVersion,
            hash: NativeSourcePlan.SettlementsContractHash)));
        var wrongMonth = Notes(); wrongMonth["period_end_exclusive"] = "2026-12-01";
        Assert.Throws<InvalidDataException>(() => new NativeSourcePlan(Job(wrongMonth, version: NativeSourcePlan.NotesVersion)));
    }
}
