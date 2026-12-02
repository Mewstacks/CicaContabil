#requires -Version 5.1
<#
D-441/PC-33: abre a conexão somente leitura com o Domínio usando a credencial guardada por
salvar-credencial-dominio.ps1 (DPAPI de máquina). Feito para a sessão SSH do usuário cica-ssh, que não pode
digitar senha. Nunca devolve nem imprime a senha; a string de conexão fica só dentro do objeto de conexão.

    Import-Module C:\CICA\acesso-remoto\CicaDominio.psm1
    $con = New-CicaDominioConnection
    try { ... } finally { $con.Dispose() }
#>
Set-StrictMode -Version 2.0
Add-Type -AssemblyName System.Data
Add-Type -AssemblyName System.Security

$script:ArquivoCredencial = Join-Path $env:ProgramData 'CICA\acesso-remoto\dominio-externo.bin'
$script:Entropia = [Text.Encoding]::UTF8.GetBytes('CICA-D441-dominio-externo')

function Test-CicaDominioCredential {
    [CmdletBinding()] param()
    return (Test-Path -LiteralPath $script:ArquivoCredencial)
}

function New-CicaDominioConnection {
    [CmdletBinding()]
    param([string] $Dsn = 'CICA_CONTAD', [switch] $NaoAbrir)
    if (-not (Test-CicaDominioCredential)) {
        throw 'Credencial do Domínio não guardada. O responsável precisa rodar salvar-credencial-dominio.ps1 no SVAPL02.'
    }
    $bytes = [Security.Cryptography.ProtectedData]::Unprotect(
        [IO.File]::ReadAllBytes($script:ArquivoCredencial), $script:Entropia,
        [Security.Cryptography.DataProtectionScope]::LocalMachine)
    try {
        $partes = [Text.Encoding]::UTF8.GetString($bytes).Split([char]10, 2)
    } finally {
        [Array]::Clear($bytes, 0, $bytes.Length)
    }
    $builder = New-Object System.Data.Odbc.OdbcConnectionStringBuilder
    $builder['DSN'] = $Dsn
    $builder['UID'] = $partes[0]
    $builder['PWD'] = $partes[1]
    $partes = $null
    $conexao = New-Object System.Data.Odbc.OdbcConnection -ArgumentList $builder.ConnectionString
    $builder.Clear()
    if (-not $NaoAbrir) {
        try { $conexao.Open() }
        catch {
            $conexao.Dispose()
            # A mensagem do driver pode conter a string de conexão: não é repassada.
            throw 'A conexão com o Domínio não abriu com a credencial guardada.'
        }
    }
    return $conexao
}

Export-ModuleMember -Function New-CicaDominioConnection, Test-CicaDominioCredential
