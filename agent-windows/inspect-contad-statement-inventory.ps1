#requires -Version 5.1
<#
D-446/PC-33: inventario dos extratos bancarios importados no Dominio, por empresa, conta e mes de 2026.
Somente leitura. Le so codigos (empresa, conta) e contagens (extratos, itens, itens ja ligados a lancamento).
Nunca seleciona valores, historicos, documentos, nomes ou saldos. Nao escreve no Dominio nem envia nada pela rede.

    powershell -NoProfile -ExecutionPolicy Bypass -File inspect-contad-statement-inventory.ps1 `
        -ModuloCredencial C:\CICA\acesso-remoto\CicaDominio.psm1 -Saida C:\caminho\inventario-extratos.json
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)] [string] $ModuloCredencial,
    [Parameter(Mandatory = $true)] [string] $Saida,
    [int] $Ano = 2026
)
Set-StrictMode -Version 2.0
$ErrorActionPreference = 'Stop'
$sql = @'
SELECT h.CODI_EMP, h.CODI_CTA, YEAR(h.COMPETENCIA) AS ANO, MONTH(h.COMPETENCIA) AS MES,
 COUNT(DISTINCT h.I_LANCAMENTO) AS EXTRATOS, COUNT(i.I_ITEM) AS ITENS,
 SUM(CASE WHEN EXISTS (SELECT 1 FROM bethadba.CTEXTRATO_BANCARIO_LANCAMENTO_ITEM_LANCTO l
   WHERE l.CODI_EMP=i.CODI_EMP AND l.I_LANCAMENTO=i.I_LANCAMENTO AND l.I_ITEM=i.I_ITEM) THEN 1 ELSE 0 END) AS LIGADOS
FROM bethadba.CTEXTRATO_BANCARIO_LANCAMENTO h
LEFT JOIN bethadba.CTEXTRATO_BANCARIO_LANCAMENTO_ITEM i ON i.CODI_EMP=h.CODI_EMP AND i.I_LANCAMENTO=h.I_LANCAMENTO
WHERE h.COMPETENCIA >= ? AND h.COMPETENCIA < ?
GROUP BY h.CODI_EMP, h.CODI_CTA, YEAR(h.COMPETENCIA), MONTH(h.COMPETENCIA)
ORDER BY 1, 2, 3, 4
'@
$inicio = Get-Date
$resultado = [ordered]@{
    version = 'contad-statement-inventory-v1'; decision = 'D-446'; year = $Ano; completed = $false
    rows = @(); values_selected = $false; erp_write_performed = $false; network_upload_performed = $false
}
Import-Module -Name $ModuloCredencial -Force
$conexao = New-CicaDominioConnection -NaoAbrir
try {
    $conexao.ConnectionTimeout = 30
    $conexao.Open()
    $comando = $conexao.CreateCommand()
    $comando.CommandText = $sql
    $comando.CommandTimeout = 300
    [void]$comando.Parameters.Add((New-Object System.Data.Odbc.OdbcParameter('@ini', [System.Data.Odbc.OdbcType]::Date)))
    [void]$comando.Parameters.Add((New-Object System.Data.Odbc.OdbcParameter('@fim', [System.Data.Odbc.OdbcType]::Date)))
    $comando.Parameters[0].Value = Get-Date -Year $Ano -Month 1 -Day 1 -Hour 0 -Minute 0 -Second 0
    $comando.Parameters[1].Value = Get-Date -Year ($Ano + 1) -Month 1 -Day 1 -Hour 0 -Minute 0 -Second 0
    $leitor = $comando.ExecuteReader()
    $linhas = New-Object System.Collections.Generic.List[object]
    try {
        while ($leitor.Read()) {
            $linhas.Add([ordered]@{
                company = [int]$leitor.GetValue(0); account = [int]$leitor.GetValue(1)
                month = ('{0:0000}-{1:00}' -f [int]$leitor.GetValue(2), [int]$leitor.GetValue(3))
                statements = [int]$leitor.GetValue(4); items = [int]$leitor.GetValue(5); linked = [int]$leitor.GetValue(6)
            })
        }
    } finally { $leitor.Dispose() }
    $resultado.rows = $linhas.ToArray()
    $resultado.completed = $true
} catch {
    $resultado.error = 'consulta_falhou'
    if ($_.Exception -is [System.Data.Odbc.OdbcException]) {
        $resultado.sql_states = @($_.Exception.Errors | ForEach-Object { $_.SQLState } | Select-Object -Unique)
    }
} finally {
    $conexao.Dispose()
}
$resultado.elapsed_seconds = [math]::Round(((Get-Date) - $inicio).TotalSeconds, 1)
$json = $resultado | ConvertTo-Json -Depth 5 -Compress
[IO.File]::WriteAllText($Saida, $json, (New-Object System.Text.UTF8Encoding($false)))
Write-Host ("completed={0} rows={1} elapsed={2}s" -f $resultado.completed, @($resultado.rows).Count, $resultado.elapsed_seconds)
