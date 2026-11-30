#requires -Version 5.1
<# Disposable Windows CI only (D-431): synthetic ODBC, synthetic company code, no ERP or real credential. #>
[CmdletBinding()]
param([string]$Scenario='')
$ErrorActionPreference='Stop'
if ($env:GITHUB_ACTIONS -ne 'true') {throw 'Ensaio exclusivo de CI Windows descartável; não executar no SVAPL02.'}
$source=Join-Path $PSScriptRoot 'inspect-contad-source-availability.ps1'

function Get-Sha256Text([string]$Text) {
    $hasher=[Security.Cryptography.SHA256]::Create()
    try {return -join ($hasher.ComputeHash([Text.Encoding]::UTF8.GetBytes($Text)) | ForEach-Object {$_.ToString('x2')})} finally {$hasher.Dispose()}
}

function New-FixtureCopy {
    $text=[IO.File]::ReadAllText($source)
    $expected="`$expectedCompanyCodeSha256 = 'fa2b7af0a811b9acde602aacb78e3638e8506dfead5fe6c3425b10b526f94bdd'"
    if ([regex]::Matches($text,[regex]::Escape($expected)).Count -ne 1) {throw 'Unexpected production scope literal.'}
    # Disposable copy only: the synthetic code 7 replaces the approved scope hash.
    $text=$text.Replace($expected,"`$expectedCompanyCodeSha256 = '"+(Get-Sha256Text '7')+"'")
    if ($Scenario -eq 'time_limit') {$text=$text.Replace('$totalMinutesLimit = 30','$totalMinutesLimit = -1')}
    $copy=Join-Path ([IO.Path]::GetTempPath()) ('source-availability-fixture-'+[Guid]::NewGuid().ToString('N')+'.ps1')
    [IO.File]::WriteAllText($copy,$text,(New-Object Text.UTF8Encoding($true)))
    return $copy
}

if ($Scenario) {
    Add-Type -AssemblyName System.Data
    Add-Type -ReferencedAssemblies System.Data,System.Xml -TypeDefinition @'
using System;
using System.Data;
using System.Data.Odbc;
using System.Text.RegularExpressions;
public sealed class SourceFixtureConnection:IDisposable {
 public static string Scenario;
 public int ConnectionTimeout {get;set;}
 public string State="Closed";
 public static SourceFixtureConnection Current;
 public SourceFixtureConnection(){Current=this;}
 public void Open(){if(ConnectionTimeout!=20)throw new Exception("Timeout");if(Scenario=="driver_failure")throw new Exception("synthetic-source-secret must never leak");State="Open";}
 public void Close(){State="Closed";}
 public void Dispose(){}
 public SourceFixtureCommand CreateCommand(){return new SourceFixtureCommand();}
 static DataTable Objects(string type,params string[][] rows){var t=new DataTable();foreach(string c in new[]{"TABLE_SCHEM","TABLE_NAME","TABLE_TYPE"})t.Columns.Add(c,typeof(string));foreach(var r in rows)t.Rows.Add(r[0],r[1],type);return t;}
 public DataTable GetSchema(string kind,string[] r){
  if((kind=="Tables"||kind=="Views")&&r.Length==3&&r[1]=="bethadba"){
   if(kind=="Views")return Objects("VIEW",new[]{"bethadba","EFVIMPOSTOS_A_PAGAR"});
   return Objects("TABLE",new[]{"bethadba","GEEMPRE"},new[]{"bethadba","CTEXTRATO_BANCARIO_LANCAMENTO_ITEM"},new[]{"bethadba","CTEXTRATO_BANCARIO_TRANSACOES_ICEBERG"},new[]{"bethadba","efsaidaspar"},new[]{"bethadba","FOEMPREGADOS"},new[]{"bethadba","EFPAGIMP_DADOS_PAGAMENTO"},new[]{"bethadba","bad-name"},new[]{"other","CTEXTRATO_OUTRO"});
  }
  if(kind!="Columns"||r.Length!=4||r[1]!="bethadba")throw new Exception("Metadata scope");
  string[][] cols;
  switch(r[2]){
   case "CTEXTRATO_BANCARIO_LANCAMENTO_ITEM":cols=new[]{new[]{"CODI_EMP","integer"},new[]{"I_LANCAMENTO","integer"},new[]{"DATA_ITEM","date"},new[]{"VALOR","numeric"}};break;
   case "CTEXTRATO_BANCARIO_TRANSACOES_ICEBERG":cols=new[]{new[]{"CODI_TRANSACAO","decimal"},new[]{"NOME_TRANSACAO","varchar"}};break;
   case "efsaidaspar":cols=new[]{new[]{"codi_emp","integer"},new[]{"vcto_par","date"},new[]{"dpag_par","date"}};break;
   case "FOEMPREGADOS":cols=new[]{new[]{"codi_emp","integer"},new[]{"admissao","date"}};break;
   case "EFPAGIMP_DADOS_PAGAMENTO":cols=new[]{new[]{"CODI_EMP","integer"},new[]{"COMPETENCIA","date"}};break;
   case "EFVIMPOSTOS_A_PAGAR":cols=new[]{new[]{"CODI_EMP","integer"},new[]{"DATA_SIM","date"},new[]{"VENCTO","date"},new[]{"COMPETENCIA","date"},new[]{"PERIODO","date"},new[]{"DATA_PARCELAMENTO","date"}};break;
   default:throw new Exception("Unexpected table "+r[2]);
  }
  var t=new DataTable();foreach(string c in new[]{"TABLE_SCHEM","TABLE_NAME","COLUMN_NAME","TYPE_NAME"})t.Columns.Add(c,typeof(string));t.Columns.Add("ORDINAL_POSITION",typeof(int));
  int i=1;foreach(var c in cols)t.Rows.Add("bethadba",r[2],c[0],c[1],i++);return t;
 }
}
public sealed class SourceFixtureCommand:IDisposable {
 public string CommandText {get;set;}
 public int CommandTimeout {get;set;}
 private OdbcCommand holder=new OdbcCommand();
 public OdbcParameterCollection Parameters {get{return holder.Parameters;}}
 static DataTable Table(int n){var t=new DataTable();for(int i=0;i<n;i++)t.Columns.Add("c"+i,typeof(int));return t;}
 public IDataReader ExecuteReader(){
  string q=CommandText.Trim();
  var count=Regex.Match(q,@"^SELECT COUNT\(\*\) FROM bethadba\.(\w+) WHERE (\w+) = \?( AND (\w+) < \?)?$");
  var months=Regex.Match(q,@"^SELECT YEAR\((\w+)\), MONTH\(\1\), COUNT\(\*\) FROM bethadba\.(\w+) WHERE (\w+) = \? AND \1 >= \? AND \1 < \? GROUP BY YEAR\(\1\), MONTH\(\1\)$");
  if(CommandTimeout!=120||(!count.Success&&!months.Success))throw new Exception("Query scope: "+q);
  if(Regex.IsMatch(q,@"(?i)\b(INSERT|UPDATE|DELETE|DROP|ALTER|EXEC|CALL|VALOR|SALDO|HISTORICO|NOME|GEEMPRE)\b"))throw new Exception("Forbidden values/write");
  string table=count.Success?count.Groups[1].Value:months.Groups[2].Value;
  string company=count.Success?count.Groups[2].Value:months.Groups[3].Value;
  if(!company.Equals("CODI_EMP",StringComparison.OrdinalIgnoreCase))throw new Exception("Company key");
  int expected=count.Success?(count.Groups[3].Success?2:1):3;
  if(Parameters.Count!=expected||Parameters[0].OdbcType!=OdbcType.Int||(int)Parameters[0].Value!=7)throw new Exception("Company binding");
  if(expected>=2&&(Parameters[1].OdbcType!=OdbcType.Date||(DateTime)Parameters[1].Value!=new DateTime(2026,9,1)))throw new Exception("Window start");
  if(expected==3&&(Parameters[2].OdbcType!=OdbcType.Date||(DateTime)Parameters[2].Value!=new DateTime(2026,12,1)))throw new Exception("Window end");
  if(table=="EFPAGIMP_DADOS_PAGAMENTO")throw new Exception("synthetic permission refusal");
  if(table=="FOEMPREGADOS"&&SourceFixtureConnection.Scenario=="connection_lost"){SourceFixtureConnection.Current.State="Broken";throw new Exception("synthetic link failure");}
  DataTable t;
  if(count.Success){
   t=Table(1);int n=0;
   if(!count.Groups[3].Success){switch(table){case "CTEXTRATO_BANCARIO_LANCAMENTO_ITEM":n=320;break;case "efsaidaspar":n=50;break;case "EFVIMPOSTOS_A_PAGAR":n=12;break;}}
   else n=table=="CTEXTRATO_BANCARIO_LANCAMENTO_ITEM"?3:1;
   t.Rows.Add(n);return t.CreateDataReader();
  }
  t=Table(3);
  if(table=="CTEXTRATO_BANCARIO_LANCAMENTO_ITEM"){t.Rows.Add(2026,9,160);t.Rows.Add(2026,10,157);}
  else if(table=="efsaidaspar")t.Rows.Add(2026,10,5);
  return t.CreateDataReader();
 }
 public void Dispose(){holder.Dispose();}
}
'@
    [SourceFixtureConnection]::Scenario=$Scenario
    function Read-Host {param([Parameter(Position=0)]$Prompt);if($Scenario -eq 'wrong_company'){return '8'};return '7'}
    function Get-Credential {
        param($UserName,$Message)
        if($Scenario -eq 'wrong_company'){throw 'Credential requested outside the approved scope.'}
        return [Management.Automation.PSCredential]::new('EXTERNO',(ConvertTo-SecureString 'synthetic-source-secret' -AsPlainText -Force))
    }
    function New-Object {
        [CmdletBinding()]param([Parameter(Position=0)][string]$TypeName,[Parameter(Position=1)][object[]]$ArgumentList)
        if($TypeName -eq 'System.Data.Odbc.OdbcConnection'){return [SourceFixtureConnection]::new()}
        Microsoft.PowerShell.Utility\New-Object @PSBoundParameters
    }
    $copy=New-FixtureCopy
    try {$global:LASTEXITCODE=0;& $copy;exit $LASTEXITCODE} finally {Remove-Item -LiteralPath $copy -Force -ErrorAction SilentlyContinue}
}

$evidence=@()
foreach($case in @('success','time_limit','connection_lost','wrong_company','driver_failure')){
    $saved=$ErrorActionPreference
    try{$ErrorActionPreference='Continue';$lines=@(& "$PSHOME\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File $MyInvocation.MyCommand.Path -Scenario $case 2>&1);$code=$LASTEXITCODE}finally{$ErrorActionPreference=$saved}
    $output=$lines | Out-String
    if($output.Contains('synthetic-source-secret') -or $output.Contains('synthetic permission refusal') -or $output.Contains('synthetic link failure')){throw 'Credential or driver message leaked.'}
    if($case -in @('success','time_limit','connection_lost')){
        $pathMatch=[regex]::Match($output,'Arquivo local restrito: (.+fontes\.json)')
        if(-not $pathMatch.Success){throw ('Missing private report: '+$output)}
        $reportPath=$pathMatch.Groups[1].Value.Trim()
        $result=[IO.File]::ReadAllText($reportPath) | ConvertFrom-Json
        Remove-Item -LiteralPath (Split-Path $reportPath) -Recurse -Force
        if($result.values_selected -or $result.erp_write_performed -or $result.agent_configuration_read -or $result.network_upload_performed -or $result.semantics_verified){throw 'False safety flag.'}
        if($case -eq 'time_limit'){
            if($code -ne 2 -or $result.completed -or $result.interrupted_reason -ne 'tempo_total_excedido'){throw 'Time limit not reported as incomplete.'}
        }elseif($case -eq 'connection_lost'){
            $lost=@($result.objects | Where-Object {$_.name -eq 'FOEMPREGADOS'})
            if($code -ne 2 -or $result.completed -or $result.interrupted_reason -ne 'conexao_perdida' -or $lost.Count -ne 1 -or $lost[0].status -ne 'erro' -or @($result.objects | Where-Object {$_.family -in @('guias_impostos','titulos_baixas')}).Count -ne 0){throw 'Lost connection not reported as incomplete.'}
        }else{
            if($code -ne 0 -or -not $result.completed -or $result.object_count -ne 6){throw ('Wrong coverage: '+$output)}
            $family=@{};foreach($f in $result.families){$family[$f.family]=$f}
            $bank=$family['extrato_bancario']
            if($bank.objects -ne 2 -or $bank.with_company_rows -ne 1 -or $bank.with_rows_in_window -ne 1 -or @($bank.tables_in_window) -notcontains 'CTEXTRATO_BANCARIO_LANCAMENTO_ITEM'){throw 'Bank statement family.'}
            if($family['titulos_baixas'].with_rows_in_window -ne 1 -or $family['folha'].with_company_rows -ne 0 -or $family['folha'].objects -ne 1){throw 'Titles or payroll family.'}
            if($family['guias_impostos'].errors -ne 1 -or $family['guias_impostos'].with_company_rows -ne 1 -or $family['guias_impostos'].with_rows_in_window -ne 0){throw 'Guides family.'}
            $objects=@{};foreach($o in $result.objects){$objects[$o.name]=$o}
            if($objects['CTEXTRATO_BANCARIO_TRANSACOES_ICEBERG'].status -ne 'sem_codigo_empresa' -or $null -ne $objects['CTEXTRATO_BANCARIO_TRANSACOES_ICEBERG'].company_rows){throw 'Table without company key was counted.'}
            $item=$objects['CTEXTRATO_BANCARIO_LANCAMENTO_ITEM']
            if($item.company_rows -ne 320 -or @($item.date_columns).Count -ne 1 -or $item.date_columns[0].before_window -ne 3 -or $item.date_columns[0].months.'2026-09' -ne 160 -or $item.date_columns[0].months.'2026-10' -ne 157 -or $item.date_columns[0].months.'2026-11' -ne 0){throw 'Monthly counts.'}
            if(@($objects['EFVIMPOSTOS_A_PAGAR'].date_columns).Count -ne 4){throw 'Date column limit.'}
            if($objects['EFPAGIMP_DADOS_PAGAMENTO'].status -ne 'erro'){throw 'Per-table error not isolated.'}
            if($objects.ContainsKey('GEEMPRE') -or $objects.ContainsKey('bad-name') -or $objects.ContainsKey('CTEXTRATO_OUTRO')){throw 'Object outside the selection.'}
        }
    }else{
        $match=[regex]::Match($output,'(?s)\{\s*"version":\s*"contad-source-availability-v1".*?\n\}')
        if(-not $match.Success){throw ('Missing JSON: '+$output)}
        $result=$match.Value | ConvertFrom-Json
        if($code -ne 1 -or $result.completed){throw ('Failure fixture accepted: '+$case)}
        if($case -eq 'wrong_company' -and $result.stage -ne 'company_prompt'){throw 'Credential requested before the scope check.'}
    }
    $evidence+=@{scenario=$case;passed=$true;exit_code=$code;real_erp=$false}
}
$folder=Join-Path $PSScriptRoot 'artifacts\validation';[void][IO.Directory]::CreateDirectory($folder)
@{passed=$true;windows=$PSVersionTable.PSVersion.ToString();source_sha256=(Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash.ToLowerInvariant();scenarios=$evidence;real_erp=$false} | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $folder 'contad-source-availability.json') -Encoding UTF8
Write-Host 'Source availability: scope hash, metadata selection, counts only, per-table errors, time limit and redaction passed.'
exit 0
