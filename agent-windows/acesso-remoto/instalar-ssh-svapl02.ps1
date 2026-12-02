#requires -Version 5.1
#requires -RunAsAdministrator
<#
D-441/PC-33: prepara o SVAPL02 para o acesso SSH da CICA pelo Cloudflare Tunnel (modo rede privada + WARP).

O que faz, nesta ordem:
  1. Instala o OpenSSH Server do Windows (ou, com -UsarMsiOpenSsh, o MSI oficial da Microsoft com SHA-256 fixo).
  2. Cria o usuário local "cica-ssh", membro de Administradores, com senha aleatória descartada (entra só por chave).
  3. Acrescenta a chave pública da CICA em administrators_authorized_keys, preservando chaves existentes.
  4. Configura o sshd: só chave, só o usuário cica-ssh, escuta em 127.0.0.1 e no IP do servidor, PowerShell.
  5. Desliga as regras de firewall do OpenSSH e cria uma que aceita a porta 22 só do próprio servidor.
  6. Instala o cloudflared 2026.11.2 (SHA-256 conferido) como serviço, com o token do túnel digitado na janela.
  7. Mostra o IP para a rota privada e a chave do servidor para o CICA fixar.

Não toca no Domínio, no agente CICA, em outros usuários nem no DSN. Não envia nada além do que o cloudflared
precisa para o túnel. O token do túnel não é exibido nem gravado em arquivo por este script.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)] [string] $ChavePublica,
    [string] $IpDoServidor,
    [switch] $UsarMsiOpenSsh,
    [switch] $SemCloudflared,
    [switch] $SubstituirSshExistente
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 2.0
$ProgressPreference = 'SilentlyContinue'
if (-not [Environment]::Is64BitProcess) { throw 'Use o Windows PowerShell de 64 bits.' }
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12

$usuario = 'cica-ssh'
$sidAdministradores = 'S-1-5-32-544'
$sidSystem = 'S-1-5-18'
$cloudflaredUrl = 'https://github.com/cloudflare/cloudflared/releases/download/2026.11.2/cloudflared-windows-amd64.msi'
$cloudflaredSha256 = 'b74b40da283fdbb45122b32af4d00b4227c80fb222c3b5ec0634a82f712c5836'
$openSshMsiUrl = 'https://github.com/PowerShell/Win32-OpenSSH/releases/download/10.4.0.0p1-Preview/OpenSSH-Win64-v10.4.0.0.msi'
$openSshMsiSha256 = '788d8643464a01eb63640a2fd746f9ed23d106b5a901a35f88dc8cd40e446ac9'
$sshDir = Join-Path $env:ProgramData 'ssh'
$utf8SemBom = New-Object System.Text.UTF8Encoding($false)

function Write-Passo([string] $texto) { Write-Host ''; Write-Host "==> $texto" -ForegroundColor Cyan }

function Get-ArquivoConferido([string] $url, [string] $sha256, [string] $nome) {
    $destino = Join-Path $env:TEMP $nome
    Invoke-WebRequest -Uri $url -OutFile $destino -UseBasicParsing
    $real = (Get-FileHash -Algorithm SHA256 -Path $destino).Hash.ToLowerInvariant()
    if ($real -ne $sha256) {
        Remove-Item -LiteralPath $destino -Force
        throw "SHA-256 de $nome diferente do esperado ($real). Nada foi instalado."
    }
    return $destino
}

function Install-Msi([string] $caminho) {
    $proc = Start-Process -FilePath 'msiexec.exe' -ArgumentList @('/i', "`"$caminho`"", '/qn', '/norestart') -Wait -PassThru
    if ($proc.ExitCode -ne 0 -and $proc.ExitCode -ne 3010) { throw "msiexec terminou com código $($proc.ExitCode)." }
}

function Set-AclSoAdminESystem([string] $caminho) {
    # O sshd do Windows recusa o arquivo se o dono não for Administradores, SYSTEM ou o próprio usuário (V-504).
    & icacls.exe $caminho /setowner "*${sidAdministradores}" | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "icacls /setowner falhou em $caminho." }
    & icacls.exe $caminho /inheritance:r /grant "*${sidAdministradores}:F" /grant "*${sidSystem}:F" | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "icacls falhou em $caminho." }
}

# --- 0. Conferências antes de mudar qualquer coisa -------------------------------------------------------------
Write-Passo 'Conferindo a chave pública e o IP'
if (-not (Test-Path -LiteralPath $ChavePublica)) { throw "Arquivo da chave pública não encontrado: $ChavePublica" }
# .NET resolve caminho relativo pela pasta do processo, não pela do PowerShell (V-504): resolve aqui.
$ChavePublica = (Resolve-Path -LiteralPath $ChavePublica).ProviderPath
$linhaChave = ([IO.File]::ReadAllText($ChavePublica)).Trim()
if ($linhaChave -notmatch '^ssh-ed25519 [A-Za-z0-9+/]+={0,2}( [^\r\n]*)?$') {
    throw 'O arquivo não parece uma chave pública Ed25519 (uma linha começando com ssh-ed25519).'
}
if ($linhaChave -match '(?i)PRIVATE KEY') { throw 'Esse arquivo é uma chave privada. Use a chave pública (.pub).' }

if (-not $IpDoServidor) {
    $config = Get-NetIPConfiguration | Where-Object { $_.IPv4DefaultGateway -and $_.NetAdapter.Status -eq 'Up' } | Select-Object -First 1
    if (-not $config) { throw 'Não achei uma interface com gateway padrão. Rode de novo com -IpDoServidor <IP>.' }
    $IpDoServidor = @($config.IPv4Address)[0].IPAddress
    $dhcp = (Get-NetIPInterface -InterfaceIndex $config.InterfaceIndex -AddressFamily IPv4).Dhcp
    if ($dhcp -eq 'Enabled') {
        Write-Warning "O IP $IpDoServidor vem do DHCP. Se ele mudar, o acesso para; peça ao TI um IP fixo ou reserva."
    }
}
$ipObjeto = $null
if (-not [Net.IPAddress]::TryParse($IpDoServidor, [ref] $ipObjeto) -or $ipObjeto.AddressFamily -ne 'InterNetwork') {
    throw "IP inválido: $IpDoServidor"
}
Write-Host "IP do servidor: $IpDoServidor"

$servicoAntes = Get-Service -Name sshd -ErrorAction SilentlyContinue
if ($servicoAntes -and -not $SubstituirSshExistente) {
    throw ('Já existe um servidor SSH (serviço sshd) neste Windows. Para não derrubar acesso de outras pessoas, ' +
        'nada foi alterado. Confirme com o TI e rode de novo com -SubstituirSshExistente.')
}
$servicoTunelAntes = Get-Service -Name cloudflared -ErrorAction SilentlyContinue
if ($servicoTunelAntes -and -not $SemCloudflared) {
    throw 'Já existe um serviço cloudflared neste Windows. Nada foi alterado; confira com o responsável de quem é.'
}

# --- 1. OpenSSH Server ------------------------------------------------------------------------------------------
Write-Passo 'Instalando o OpenSSH Server'
if (-not $servicoAntes) {
    if ($UsarMsiOpenSsh) {
        Install-Msi (Get-ArquivoConferido $openSshMsiUrl $openSshMsiSha256 'OpenSSH-Win64-v10.4.0.0.msi')
    } else {
        $recurso = Get-WindowsCapability -Online | Where-Object { $_.Name -like 'OpenSSH.Server*' } | Select-Object -First 1
        if (-not $recurso) { throw 'Recurso OpenSSH.Server não encontrado. Rode de novo com -UsarMsiOpenSsh.' }
        if ($recurso.State -ne 'Installed') {
            try { Add-WindowsCapability -Online -Name $recurso.Name | Out-Null }
            catch { throw 'O Windows não conseguiu instalar o OpenSSH (WSUS ou sem internet?). Rode de novo com -UsarMsiOpenSsh.' }
        }
    }
}
$servico = Get-Service -Name sshd -ErrorAction SilentlyContinue
if (-not $servico) { throw 'O serviço sshd não apareceu após a instalação.' }
$sshdExe = ((Get-CimInstance Win32_Service -Filter "Name='sshd'").PathName).Trim('"')
# Primeira partida gera as chaves do servidor e a pasta ProgramData\ssh.
if ($servico.Status -ne 'Running') { Start-Service sshd }
Stop-Service sshd
if (-not (Test-Path -LiteralPath (Join-Path $sshDir 'ssh_host_ed25519_key.pub'))) { throw 'Chave Ed25519 do servidor não foi gerada.' }

# --- 2. Usuário cica-ssh ----------------------------------------------------------------------------------------
Write-Passo "Criando o usuário local $usuario (administrador, só por chave)"
if (-not (Get-LocalUser -Name $usuario -ErrorAction SilentlyContinue)) {
    $bytes = New-Object byte[] 48
    $rng = [Security.Cryptography.RandomNumberGenerator]::Create()
    $rng.GetBytes($bytes)
    $rng.Dispose()
    $senha = ConvertTo-SecureString -String ([Convert]::ToBase64String($bytes) + 'aA1!') -AsPlainText -Force
    [Array]::Clear($bytes, 0, $bytes.Length)
    New-LocalUser -Name $usuario -Password $senha -PasswordNeverExpires -AccountNeverExpires `
        -Description 'CICA: acesso SSH somente por chave (D-441)' | Out-Null
    $senha.Dispose()
    Write-Host 'Usuário criado; a senha aleatória foi descartada.'
} else {
    Write-Host 'Usuário já existia; mantido.'
}
# Add-LocalGroupMember -SID falhou no SVAPL02 ("grupo S-1-5-32-544 não encontrado", V-504): usa o nome local do
# grupo traduzido do SID e o provedor WinNT, que funciona em qualquer idioma do Windows.
$nomeAdministradores = (New-Object Security.Principal.SecurityIdentifier($sidAdministradores)).Translate(
    [Security.Principal.NTAccount]).Value.Split('\')[-1]
$grupo = [ADSI]"WinNT://$env:COMPUTERNAME/$nomeAdministradores,group"
$membros = @($grupo.Invoke('Members') | ForEach-Object { $_.GetType().InvokeMember('Name', 'GetProperty', $null, $_, $null) })
if ($membros -notcontains $usuario) { $grupo.Add("WinNT://$env:COMPUTERNAME/$usuario,user") }
Write-Host "Usuário $usuario no grupo $nomeAdministradores."

# --- 3. Chave pública -------------------------------------------------------------------------------------------
Write-Passo 'Gravando a chave pública da CICA'
$arquivoChaves = Join-Path $sshDir 'administrators_authorized_keys'
$linhas = @()
if (Test-Path -LiteralPath $arquivoChaves) { $linhas = @([IO.File]::ReadAllLines($arquivoChaves) | Where-Object { $_.Trim() }) }
if ($linhas -notcontains $linhaChave) { $linhas += $linhaChave }
[IO.File]::WriteAllText($arquivoChaves, (($linhas -join "`n") + "`n"), $utf8SemBom)
Set-AclSoAdminESystem $arquivoChaves
Write-Host "Chaves no arquivo: $($linhas.Count) (as existentes foram preservadas)."

# --- 4. sshd_config ---------------------------------------------------------------------------------------------
Write-Passo 'Configurando o sshd'
$arquivoConfig = Join-Path $sshDir 'sshd_config'
# O sshd confere o nome com o prefixo que o Windows devolve (ex.: contad\cica-ssh); só o nome curto é recusado (V-504).
$contaCompleta = (New-Object Security.Principal.NTAccount($usuario)).Translate([Security.Principal.SecurityIdentifier]).Translate(
    [Security.Principal.NTAccount]).Value.ToLowerInvariant()
$usuariosPermitidos = (@($usuario, $contaCompleta) | Select-Object -Unique) -join ' '
if (Test-Path -LiteralPath $arquivoConfig) {
    $copia = "$arquivoConfig.antes-cica-" + (Get-Date -Format 'yyyyMMdd-HHmmss')
    Copy-Item -LiteralPath $arquivoConfig -Destination $copia
    Write-Host "Configuração anterior guardada em $copia"
}
$config = @"
# CICA D-441: gerado por instalar-ssh-svapl02.ps1. Acesso só por chave, só o usuário $usuario.
Port 22
AddressFamily inet
ListenAddress 127.0.0.1
ListenAddress $IpDoServidor
PubkeyAuthentication yes
PasswordAuthentication no
PermitEmptyPasswords no
AllowUsers $usuariosPermitidos
AuthorizedKeysFile __PROGRAMDATA__/ssh/administrators_authorized_keys
LoginGraceTime 30
MaxAuthTries 3
MaxSessions 4
ClientAliveInterval 60
ClientAliveCountMax 5
AllowAgentForwarding no
AllowTcpForwarding no
PermitTunnel no
Subsystem sftp sftp-server.exe
"@
[IO.File]::WriteAllText($arquivoConfig, ($config -replace "`r`n", "`n"), $utf8SemBom)
& $sshdExe -t
if ($LASTEXITCODE -ne 0) { throw 'O sshd recusou a configuração (sshd -t). A cópia anterior está ao lado do arquivo.' }

New-Item -Path 'HKLM:\SOFTWARE\OpenSSH' -Force | Out-Null
New-ItemProperty -Path 'HKLM:\SOFTWARE\OpenSSH' -Name DefaultShell -PropertyType String -Force `
    -Value (Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe') | Out-Null

Set-Service -Name sshd -StartupType Automatic
# O sshd já foi iniciado no passo 1 com a configuração padrão; Start-Service não relê o arquivo (V-504).
Restart-Service sshd -Force

# --- 5. Firewall ------------------------------------------------------------------------------------------------
Write-Passo 'Restringindo a porta 22 ao próprio servidor'
Get-NetFirewallRule -ErrorAction SilentlyContinue |
    Where-Object { $_.Name -like 'OpenSSH*' -or $_.DisplayName -like '*OpenSSH*' } |
    ForEach-Object { Disable-NetFirewallRule -Name $_.Name; Write-Host "Regra desligada: $($_.DisplayName)" }
Get-NetFirewallRule -Name 'CICA-SSH-Tunel' -ErrorAction SilentlyContinue | Remove-NetFirewallRule
New-NetFirewallRule -Name 'CICA-SSH-Tunel' -DisplayName 'CICA SSH (só pelo túnel local, D-441)' -Direction Inbound `
    -Protocol TCP -LocalPort 22 -LocalAddress $IpDoServidor -RemoteAddress $IpDoServidor -Action Allow -Profile Any | Out-Null
$outras = Get-NetFirewallPortFilter -Protocol TCP -ErrorAction SilentlyContinue | Where-Object { $_.LocalPort -eq '22' } |
    Get-NetFirewallRule | Where-Object { $_.Enabled -eq 'True' -and $_.Direction -eq 'Inbound' -and $_.Action -eq 'Allow' -and $_.Name -ne 'CICA-SSH-Tunel' }
foreach ($regra in @($outras)) { if ($regra) { Write-Warning "Outra regra ainda libera a porta 22: $($regra.DisplayName)" } }

# --- 6. cloudflared ---------------------------------------------------------------------------------------------
if (-not $SemCloudflared) {
    Write-Passo 'Instalando o cloudflared 2026.11.2'
    Install-Msi (Get-ArquivoConferido $cloudflaredUrl $cloudflaredSha256 'cloudflared-windows-amd64.msi')
    $exe = @(
        (Join-Path ${env:ProgramFiles(x86)} 'cloudflared\cloudflared.exe'),
        (Join-Path $env:ProgramFiles 'cloudflared\cloudflared.exe')
    ) | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
    if (-not $exe) { throw 'cloudflared.exe não encontrado após a instalação.' }
    $tokenSeguro = Read-Host 'Cole o token do túnel (Cloudflare Zero Trust > Networks > Tunnels) e tecle Enter' -AsSecureString
    $ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($tokenSeguro)
    try {
        $token = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($ptr).Trim()
        if ($token -notmatch '^eyJ[A-Za-z0-9+/=_-]{40,}$') { throw 'Isso não parece um token de túnel (deve começar com eyJ).' }
        & $exe service install $token | Out-Null
        if ($LASTEXITCODE -ne 0) { throw "cloudflared service install terminou com código $LASTEXITCODE." }
    } finally {
        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($ptr)
        $token = $null
        $tokenSeguro.Dispose()
    }
    Start-Sleep -Seconds 5
    $tunel = Get-Service -Name cloudflared -ErrorAction SilentlyContinue
    if (-not $tunel -or $tunel.Status -ne 'Running') { throw 'O serviço cloudflared não ficou em execução.' }
    Write-Host 'Serviço cloudflared em execução.'
}

# --- 7. Resultado ------------------------------------------------------------------------------------------------
$hostKey = ((([IO.File]::ReadAllText((Join-Path $sshDir 'ssh_host_ed25519_key.pub'))).Trim() -split '\s+')[0..1]) -join ' '
$escutando = @(Get-NetTCPConnection -State Listen -LocalPort 22 -ErrorAction SilentlyContinue | ForEach-Object { $_.LocalAddress }) -join ', '
Write-Host ''
Write-Host '================ COPIE DAQUI ATÉ O FIM E COLE NO CHAT DO CICA ================' -ForegroundColor Green
Write-Host "servidor: $env:COMPUTERNAME"
Write-Host "rota_privada: $IpDoServidor/32"
Write-Host "sshd_escutando: $escutando"
Write-Host "chave_do_servidor: $IpDoServidor $hostKey"
Write-Host "cloudflared: $(if ($SemCloudflared) { 'não instalado nesta execução' } else { (Get-Service cloudflared).Status })"
Write-Host '==============================================================================' -ForegroundColor Green
Write-Host ''
Write-Host 'Para retirar o acesso depois: Stop-Service cloudflared; Disable-LocalUser cica-ssh;'
Write-Host '  Remove-NetFirewallRule -Name CICA-SSH-Tunel; e apague o túnel no painel da Cloudflare.'
