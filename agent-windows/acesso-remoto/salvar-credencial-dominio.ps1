#requires -Version 5.1
#requires -RunAsAdministrator
<#
D-441/PC-33: o responsável digita UMA vez a credencial somente leitura do Domínio (EXTERNO) no SVAPL02.

O script testa a conexão pelo DSN de sistema e, só se ela abrir, guarda usuário e senha cifrados com DPAPI de
máquina num arquivo que só Administradores e SYSTEM leem. A sessão SSH da CICA (usuário cica-ssh) lê esse arquivo
pelo módulo CicaDominio.psm1. A senha nunca é exibida, registrada em log ou enviada pela rede.
Para apagar: Remove-Item "$env:ProgramData\CICA\acesso-remoto\dominio-externo.bin"
#>
[CmdletBinding()]
param(
    [string] $Dsn = 'CICA_CONTAD',
    [string] $Usuario = 'EXTERNO'
)
$ErrorActionPreference = 'Stop'
if (-not [Environment]::Is64BitProcess) { throw 'Use o Windows PowerShell de 64 bits.' }
Add-Type -AssemblyName System.Data
Add-Type -AssemblyName System.Security

$pasta = Join-Path $env:ProgramData 'CICA\acesso-remoto'
$arquivo = Join-Path $pasta 'dominio-externo.bin'
$entropia = [Text.Encoding]::UTF8.GetBytes('CICA-D441-dominio-externo')

$dsnSistema = Get-OdbcDsn -Name $Dsn -DsnType System -Platform '64-bit' -ErrorAction SilentlyContinue
if (-not $dsnSistema) {
    throw "O DSN '$Dsn' não existe como DSN de sistema de 64 bits. A sessão SSH não enxerga DSN de usuário."
}

$credencial = Get-Credential -UserName $Usuario -Message 'Somente leitura: credencial local do Domínio. Não a envie ao chat.'
if ($null -eq $credencial) { throw 'Cancelado; nada foi gravado.' }

$builder = New-Object System.Data.Odbc.OdbcConnectionStringBuilder
$builder['DSN'] = $Dsn
$builder['UID'] = $credencial.UserName
$builder['PWD'] = $credencial.GetNetworkCredential().Password
$conexao = New-Object System.Data.Odbc.OdbcConnection -ArgumentList $builder.ConnectionString
try {
    $conexao.Open()
} catch {
    # Não exibe a mensagem do driver: ela pode conter a string de conexão.
    throw 'A conexão com o Domínio não abriu com essa credencial; nada foi gravado.'
} finally {
    $conexao.Dispose()
    $builder.Clear()
}

$texto = $credencial.UserName + "`n" + $credencial.GetNetworkCredential().Password
$bytes = [Text.Encoding]::UTF8.GetBytes($texto)
$texto = $null
try {
    $cifrado = [Security.Cryptography.ProtectedData]::Protect($bytes, $entropia, [Security.Cryptography.DataProtectionScope]::LocalMachine)
} finally {
    [Array]::Clear($bytes, 0, $bytes.Length)
}

New-Item -ItemType Directory -Path $pasta -Force | Out-Null
& icacls.exe $pasta /inheritance:r /grant '*S-1-5-32-544:(OI)(CI)F' /grant '*S-1-5-18:(OI)(CI)F' | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'Não consegui restringir a pasta; nada foi gravado.' }
[IO.File]::WriteAllBytes($arquivo, $cifrado)
$credencial = $null

Write-Host ''
Write-Host "Credencial conferida no DSN '$Dsn' e guardada cifrada em $arquivo (só Administradores e SYSTEM)." -ForegroundColor Green
