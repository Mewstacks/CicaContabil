#requires -Version 5.1
<# Disposable Windows CI only (D-438): synthetic ODBC, synthetic company code, no ERP or real credential. #>
[CmdletBinding()]
param([string]$Scenario='')
$ErrorActionPreference='Stop'
if ($env:GITHUB_ACTIONS -ne 'true') {throw 'Ensaio exclusivo de CI Windows descartável; não executar no SVAPL02.'}
$source=Join-Path $PSScriptRoot 'inspect-contad-ledger-patterns.ps1'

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
    if ($Scenario -eq 'row_limit') {$text=$text.Replace('$rowLimit = 200000','$rowLimit = 3')}
    $copy=Join-Path ([IO.Path]::GetTempPath()) ('ledger-patterns-fixture-'+[Guid]::NewGuid().ToString('N')+'.ps1')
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
public sealed class PatternFixtureConnection:IDisposable {
 public static string Scenario;
 public int ConnectionTimeout {get;set;}
 public string State="Closed";
 public static PatternFixtureConnection Current;
 public PatternFixtureConnection(){Current=this;}
 public void Open(){if(ConnectionTimeout!=20)throw new Exception("Timeout");if(Scenario=="driver_failure")throw new Exception("synthetic-pattern-secret must never leak");State="Open";}
 public void Close(){State="Closed";}
 public void Dispose(){}
 public PatternFixtureCommand CreateCommand(){return new PatternFixtureCommand();}
 public DataTable GetSchema(string kind,string[] r){
  if(kind=="Tables"&&r.Length==3&&r[1]=="bethadba"){
   var t=new DataTable();foreach(string c in new[]{"TABLE_SCHEM","TABLE_NAME","TABLE_TYPE"})t.Columns.Add(c,typeof(string));
   t.Rows.Add("bethadba","EFTIPO_BAIXA","TABLE");t.Rows.Add("bethadba","EFFORMAS_PAGAMENTO","TABLE");t.Rows.Add("bethadba","CTTIPO_PAGTO_EMPRESA","TABLE");t.Rows.Add("bethadba","CTLANCTO","TABLE");t.Rows.Add("other","TIPO_BAIXA","TABLE");
   return t;
  }
  if(kind!="Columns"||r.Length!=4||r[1]!="bethadba")throw new Exception("Metadata scope");
  string[] cols;
  switch(r[2]){
   case "EFTIPO_BAIXA":cols=new[]{"CODIGO","DESCRICAO"};break;
   case "EFFORMAS_PAGAMENTO":cols=new[]{"CODIGO","DESCRICAO"};break;
   case "CTTIPO_PAGTO_EMPRESA":cols=new[]{"CODI_EMP","CODIGO","DESCRICAO"};break;
   default:throw new Exception("Unexpected table "+r[2]);
  }
  var t2=new DataTable();foreach(string c in new[]{"TABLE_SCHEM","TABLE_NAME","COLUMN_NAME"})t2.Columns.Add(c,typeof(string));t2.Columns.Add("ORDINAL_POSITION",typeof(int));
  int i=1;foreach(var c in cols)t2.Rows.Add("bethadba",r[2],c,i++);return t2;
 }
}
public sealed class PatternFixtureCommand:IDisposable {
 public string CommandText {get;set;}
 public int CommandTimeout {get;set;}
 private OdbcCommand holder=new OdbcCommand();
 public OdbcParameterCollection Parameters {get{return holder.Parameters;}}
 const string Entries="SELECT TOP 200001 l.codi_lote, l.data_lan, l.cdeb_lan, l.ccre_lan, l.vlor_lan, l.chis_lan, l.codi_his, l.CODI_EMP_PLANO FROM bethadba.CTLANCTO l WHERE l.codi_emp = ? AND l.data_lan >= ? AND l.data_lan < ? ORDER BY l.codi_lote, l.nume_lan";
 const string Chart="SELECT TOP 50001 a.codi_cta, a.nome_cta, a.clas_cta FROM bethadba.CTCONTAS a WHERE a.codi_emp = ?";
 void Int(int index,int value){if(Parameters[index].OdbcType!=OdbcType.Int||(int)Parameters[index].Value!=value)throw new Exception("Int binding");}
 void Day(int index,DateTime value){if(Parameters[index].OdbcType!=OdbcType.Date||(DateTime)Parameters[index].Value!=value)throw new Exception("Date binding");}
 public IDataReader ExecuteReader(){
  string q=CommandText.Trim();
  if(CommandTimeout!=120)throw new Exception("Timeout");
  if(Regex.IsMatch(q,@"(?i)\b(INSERT|UPDATE|DELETE|DROP|ALTER|EXEC|CALL|GRANT|ndoc_lan)\b"))throw new Exception("Forbidden statement or column");
  if(q==Entries){
   if(Parameters.Count!=3)throw new Exception("Entries binding");Int(0,7);Day(1,new DateTime(2025,10,1));Day(2,new DateTime(2026,11,1));
   var t=new DataTable();t.Columns.Add("lote",typeof(int));t.Columns.Add("data",typeof(DateTime));t.Columns.Add("deb",typeof(int));t.Columns.Add("cre",typeof(int));t.Columns.Add("valor",typeof(decimal));t.Columns.Add("hist",typeof(string));t.Columns.Add("codhis",typeof(int));t.Columns.Add("plano",typeof(int));
   // Two cobranca lots with interest split, two PIX receipts with payer names and CPF, one profit PIX.
   t.Rows.Add(10,new DateTime(2025,10,3),8,0,new decimal(110.50),"LIQ.COBRANCA SIMPLES 0001",1,212);
   t.Rows.Add(10,new DateTime(2025,10,3),0,9,new decimal(100.00),"LIQ.COBRANCA SIMPLES 0001",1,212);
   t.Rows.Add(10,new DateTime(2025,10,3),0,132,new decimal(10.50),"JUROS COBRANCA 0001",1,212);
   t.Rows.Add(11,new DateTime(2025,11,4),8,0,new decimal(220.00),"LIQ.COBRANCA SIMPLES 0002",1,212);
   t.Rows.Add(11,new DateTime(2025,11,4),0,9,new decimal(210.00),"LIQ.COBRANCA SIMPLES 0002",1,212);
   t.Rows.Add(11,new DateTime(2025,11,4),0,132,new decimal(10.00),"JUROS COBRANCA 0002",1,212);
   t.Rows.Add(12,new DateTime(2026,1,5),8,9,new decimal(55.00),"PIX RECEBIDO FULANO DE TAL SECRETO 12345678900",2,212);
   t.Rows.Add(13,new DateTime(2026,2,6),8,9,new decimal(45.00),"PIX RECEBIDO BELTRANA SECRETA 98765432100",2,212);
   t.Rows.Add(14,new DateTime(2026,10,30),385,8,new decimal(1000.00),"PIX DISTRIBUICAO LUCROS",3,212);
   t.Rows.Add(15,new DateTime(2026,10,31),386,8,new decimal(1000.00),null,DBNull.Value,212);
   return t.CreateDataReader();
  }
  if(q==Chart){
   if(Parameters.Count!=1)throw new Exception("Chart binding");Int(0,212);
   var t=new DataTable();t.Columns.Add("c",typeof(int));t.Columns.Add("n",typeof(string));t.Columns.Add("k",typeof(string));
   t.Rows.Add(8,"BANCO FICTICIO  ","1101");t.Rows.Add(9,"COBRANCA","1102");t.Rows.Add(132,"JUROS ATIVOS","3101");t.Rows.Add(385,"EMPRESTIMO SOCIO A","1201");t.Rows.Add(386,"EMPRESTIMO SOCIO B","1202");t.Rows.Add(999,"CONTA NAO USADA SECRETA","9999");
   return t.CreateDataReader();
  }
  var lookup=Regex.Match(q,@"^SELECT TOP 31 (CODIGO, DESCRICAO) FROM bethadba\.(EFTIPO_BAIXA|EFFORMAS_PAGAMENTO)$");
  if(!lookup.Success||Parameters.Count!=0)throw new Exception("Query scope: "+q);
  if(lookup.Groups[2].Value=="EFFORMAS_PAGAMENTO"&&PatternFixtureConnection.Scenario=="connection_lost"){PatternFixtureConnection.Current.State="Broken";throw new Exception("synthetic link failure");}
  var l=new DataTable();l.Columns.Add("CODIGO",typeof(int));l.Columns.Add("DESCRICAO",typeof(string));
  if(lookup.Groups[2].Value=="EFTIPO_BAIXA"){string[] names={"Pagamento","Desconto","Abatimento","Juros","Devolucao"};for(int i=0;i<names.Length;i++)l.Rows.Add(i+1,names[i]);}
  else{for(int i=0;i<40;i++)l.Rows.Add(i,"Forma "+i);}
  return l.CreateDataReader();
 }
 public void Dispose(){holder.Dispose();}
}
'@
    [PatternFixtureConnection]::Scenario=$Scenario
    function Read-Host {param([Parameter(Position=0)]$Prompt);if($Scenario -eq 'saved_credential'){throw 'Prompt over SSH.'};if($Scenario -eq 'wrong_company'){return '8'};return '7'}
    function Get-Credential {
        param($UserName,$Message)
        if($Scenario -eq 'saved_credential'){throw 'Credential prompt over SSH.'}
        if($Scenario -eq 'wrong_company'){throw 'Credential requested outside the approved scope.'}
        return [Management.Automation.PSCredential]::new('EXTERNO',(ConvertTo-SecureString 'synthetic-pattern-secret' -AsPlainText -Force))
    }
    function New-Object {
        [CmdletBinding()]param([Parameter(Position=0)][string]$TypeName,[Parameter(Position=1)][object[]]$ArgumentList)
        if($TypeName -eq 'System.Data.Odbc.OdbcConnection'){return [PatternFixtureConnection]::new()}
        Microsoft.PowerShell.Utility\New-Object @PSBoundParameters
    }
    $copy=New-FixtureCopy
    $arguments=@{}
    $module=$null
    if($Scenario -eq 'saved_credential'){
        # Stand-in for CicaDominio.psm1 (D-441): same function, synthetic connection, no DPAPI file.
        $module=Join-Path ([IO.Path]::GetTempPath()) ('CicaDominio-fixture-'+[Guid]::NewGuid().ToString('N')+'.psm1')
        [IO.File]::WriteAllText($module,'function New-CicaDominioConnection { param([string]$Dsn=''CICA_CONTAD'',[switch]$NaoAbrir); if(-not $NaoAbrir){throw ''must not open''}; return [PatternFixtureConnection]::new() }')
        $arguments=@{CodigoEmpresa='7';ModuloCredencial=$module}
    }
    try {$global:LASTEXITCODE=0;& $copy @arguments;exit $LASTEXITCODE} finally {
        Remove-Item -LiteralPath $copy -Force -ErrorAction SilentlyContinue
        if($module){Remove-Item -LiteralPath $module -Force -ErrorAction SilentlyContinue}
    }
}

$evidence=@()
foreach($case in @('success','saved_credential','time_limit','row_limit','connection_lost','wrong_company','driver_failure')){
    $saved=$ErrorActionPreference
    try{$ErrorActionPreference='Continue';$lines=@(& "$PSHOME\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File $MyInvocation.MyCommand.Path -Scenario $case 2>&1);$code=$LASTEXITCODE}finally{$ErrorActionPreference=$saved}
    $output=$lines | Out-String
    if($output.Contains('synthetic-pattern-secret') -or $output.Contains('synthetic link failure')){throw 'Credential or driver message leaked.'}
    if($case -in @('success','saved_credential','time_limit','row_limit','connection_lost')){
        $pathMatch=[regex]::Match($output,'Arquivo local restrito: (.+padroes\.json)')
        if(-not $pathMatch.Success){throw ('Missing private report: '+$output)}
        $reportPath=$pathMatch.Groups[1].Value.Trim()
        $raw=[IO.File]::ReadAllText($reportPath)
        $result=$raw | ConvertFrom-Json
        Remove-Item -LiteralPath (Split-Path $reportPath) -Recurse -Force
        if($result.single_entries_exported -or $result.individual_amounts_exported -or $result.documents_exported -or $result.full_history_exported -or $result.erp_write_performed -or $result.agent_configuration_read -or $result.network_upload_performed){throw 'False safety flag.'}
        foreach($leak in @('SECRETO','SECRETA','12345678900','98765432100','TAL','CONTA NAO USADA')){if($raw.Contains($leak)){throw ('Private text leaked: '+$leak)}}
        if($case -eq 'time_limit'){
            if($code -ne 2 -or $result.completed -or $result.interrupted_reason -ne 'tempo_total_excedido'){throw 'Time limit not reported as incomplete.'}
        }elseif($case -eq 'row_limit'){
            if($code -ne 2 -or $result.completed -or $result.interrupted_reason -ne 'linhas_acima_do_limite' -or $result.rows_read -ne 4){throw 'Row limit not reported as incomplete.'}
        }elseif($case -eq 'connection_lost'){
            $lost=@($result.lookups | Where-Object {$_.name -eq 'EFFORMAS_PAGAMENTO'})
            if($code -ne 2 -or $result.completed -or $result.interrupted_reason -ne 'conexao_perdida' -or $lost.Count -ne 1 -or $lost[0].status -ne 'erro'){throw 'Lost connection not reported as incomplete.'}
        }elseif($case -eq 'saved_credential'){
            if($code -ne 0 -or -not $result.completed -or $result.rows_read -ne 10 -or $result.credential_source -ne 'saved_dpapi_d441'){throw ('Saved credential run: '+$output)}
        }else{
            if($code -ne 0 -or -not $result.completed -or $result.rows_read -ne 10 -or $result.lots_read -ne 6 -or $result.credential_source -ne 'typed'){throw ('Wrong coverage: '+$output)}
            $pairs=@{};foreach($p in $result.pairs){$pairs[('{0}|{1}|{2}' -f $p.debit,$p.credit,$p.template)]=$p}
            $cobranca=$pairs['8|0|H1|LIQ.COBRANCA SIMPLES #']
            if($null -eq $cobranca -or $cobranca.entries -ne 2 -or $cobranca.lots -ne 2 -or $cobranca.total_cents -ne 33050 -or $cobranca.months.'2025-10' -ne 1 -or $cobranca.months.'2025-11' -ne 1){throw 'Cobranca pair.'}
            $juros=$pairs['0|132|H1|JUROS COBRANCA #']
            if($null -eq $juros -or $juros.entries -ne 2 -or $juros.total_cents -ne 2050){throw 'Interest pair.'}
            $pix=$pairs['8|9|H2|PIX RECEBIDO FULANO']
            if($null -eq $pix -or $pix.total_cents -ne 5500){throw 'PIX template must keep three words only.'}
            if($null -eq $pairs['386|8|H0|']){throw 'Entry without history.'}
            $shape=@($result.lot_shapes | Where-Object {$_.template -eq 'H1|LIQ.COBRANCA SIMPLES #'})
            if($shape.Count -ne 1 -or $shape[0].lots -ne 2 -or $shape[0].lines -ne 6 -or (@($shape[0].debits) -join ',') -ne '8' -or (@($shape[0].credits) -join ',') -ne '9,132' -or $shape[0].debit_total_cents -ne 33050){throw 'Lot shape.'}
            if($result.accounts.'8'.name -ne 'BANCO FICTICIO' -or $result.accounts.'132'.classification -ne '3101' -or $null -ne $result.accounts.'999'){throw 'Chart names limited to used accounts.'}
            $lookups=@{};foreach($l in $result.lookups){$lookups[$l.name]=$l}
            if($lookups['EFTIPO_BAIXA'].status -ne 'ok' -or @($lookups['EFTIPO_BAIXA'].rows).Count -ne 5 -or $lookups['EFTIPO_BAIXA'].rows[4][1] -ne 'Devolucao'){throw 'Write-off types lookup.'}
            if($lookups['EFFORMAS_PAGAMENTO'].status -ne 'mais_de_30_linhas' -or @($lookups['EFFORMAS_PAGAMENTO'].rows).Count -ne 0){throw 'Large lookup must not be exported.'}
            if($lookups['CTTIPO_PAGTO_EMPRESA'].status -ne 'tem_codigo_empresa' -or @($lookups['CTTIPO_PAGTO_EMPRESA'].rows).Count -ne 0){throw 'Company table must not be read.'}
            if($lookups.ContainsKey('CTLANCTO') -or $lookups.ContainsKey('TIPO_BAIXA')){throw 'Object outside the selection.'}
        }
    }else{
        $match=[regex]::Match($output,'(?s)\{\s*"version":\s*"contad-ledger-patterns-v1".*?\n\}')
        if(-not $match.Success){throw ('Missing JSON: '+$output)}
        $result=$match.Value | ConvertFrom-Json
        if($code -ne 1 -or $result.completed){throw ('Failure fixture accepted: '+$case)}
        if($case -eq 'wrong_company' -and $result.stage -ne 'company_prompt'){throw 'Credential requested before the scope check.'}
    }
    $evidence+=@{scenario=$case;passed=$true;exit_code=$code;real_erp=$false}
}
$folder=Join-Path $PSScriptRoot 'artifacts\validation';[void][IO.Directory]::CreateDirectory($folder)
@{passed=$true;windows=$PSVersionTable.PSVersion.ToString();source_sha256=(Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash.ToLowerInvariant();scenarios=$evidence;real_erp=$false} | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $folder 'contad-ledger-patterns.json') -Encoding UTF8
Write-Host 'Ledger patterns: scope hash, aggregates only, templates without names or numbers, lookups, limits and redaction passed.'
exit 0
