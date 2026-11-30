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
    private static JsonElement Job(SortedDictionary<string, object> scope, string? revision = null, string? hash = null) =>
        JsonSerializer.SerializeToElement(new {
            id = Capture, version = NativeSourcePlan.Version,
            contract_hash = hash ?? NativeSourcePlan.LocalContractHash,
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
        foreach (string query in NativeSourcePlan.StatementQueries.Concat(NativeSourcePlan.PositionQueries))
        {
            string sql = plan.Query(query).ToUpperInvariant();
            Assert.Matches(@"^(WITH|SELECT)\b", sql.TrimStart());
            Assert.DoesNotMatch(@"\b(INSERT|UPDATE|DELETE|MERGE|DROP|ALTER|CREATE|CALL|EXEC)\b", sql);
        }
    }
}
