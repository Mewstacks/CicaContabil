param(
  [ValidatePattern('^\d+\.\d+\.\d+(\.\d+)?$')]
  [string]$Version = '1.0.15',
  # D-447: leva o repasse MCP (Python embutido e dominio-mcp) na pasta McpRelay do agente.
  [switch]$WithMcpRelay
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$artifacts = Join-Path $root 'artifacts'
$service = Join-Path $artifacts 'service'
$configurator = Join-Path $artifacts 'configurator'
$diagnosticScript = Join-Path $root 'diagnosticar.ps1'
New-Item -ItemType Directory -Force -Path $artifacts | Out-Null
$mcpRelay = Join-Path $artifacts 'mcp-relay'
foreach ($output in @($service, $configurator, $mcpRelay)) {
  if (Test-Path -LiteralPath $output) { Remove-Item -LiteralPath $output -Recurse -Force }
}
dotnet publish (Join-Path $root 'src\Cica.Agent.Service\Cica.Agent.Service.csproj') -c Release -o $service `
  -p:Version=$Version
if ($LASTEXITCODE -ne 0) { throw 'A publicação do serviço falhou.' }
dotnet publish (Join-Path $root 'src\Cica.Agent.Configurator\Cica.Agent.Configurator.csproj') -c Release -o $configurator `
  -p:Version=$Version
if ($LASTEXITCODE -ne 0) { throw 'A publicação do configurador falhou.' }
# A ponte ODBC vai numa subpasta do serviço. Os dois são autocontidos e de
# arquiteturas diferentes: na mesma pasta, o runtime x86 da ponte sobrescreveria o
# x64 do serviço arquivo por arquivo. O instalador recolhe a pasta inteira.
dotnet publish (Join-Path $root 'src\Cica.Agent.OdbcBridge\Cica.Agent.OdbcBridge.csproj') -c Release `
  -o (Join-Path $service 'odbc-bridge') -p:Version=$Version
if ($LASTEXITCODE -ne 0) { throw 'A publicação da ponte ODBC falhou.' }
$expectedFiles = @(
  (Join-Path $service 'Cica.Agent.Service.exe'),
  (Join-Path $service 'odbc-bridge\Cica.Agent.OdbcBridge.exe'),
  (Join-Path $configurator 'Cica.Agent.Configurator.exe'),
  $diagnosticScript
)
foreach ($expectedFile in $expectedFiles) {
  if (-not (Test-Path -LiteralPath $expectedFile -PathType Leaf)) {
    throw "Arquivo obrigatório ausente do pacote: $expectedFile"
  }
}
$relayArguments = @()
if ($WithMcpRelay) {
  & (Join-Path $root 'build-mcp-relay.ps1') -Output $mcpRelay
  if (-not (Test-Path -LiteralPath (Join-Path $mcpRelay 'python\python.exe') -PathType Leaf)) {
    throw 'O repasse MCP não foi montado.'
  }
  $relayArguments = @("-p:McpRelayDir=$mcpRelay")
}
dotnet build (Join-Path $root 'installer\Cica.Agent.Installer.wixproj') -c Release `
  -p:ServiceDir=$service -p:ConfiguratorDir=$configurator -p:DiagnosticScript=$diagnosticScript `
  -p:InstallerVersion=$Version @relayArguments
if ($LASTEXITCODE -ne 0) { throw 'A construção do MSI falhou.' }
$msi = Get-ChildItem -LiteralPath (Join-Path $root 'installer\bin') -Filter '*.msi' -Recurse |
  Sort-Object LastWriteTimeUtc -Descending |
  Select-Object -First 1
if (-not $msi) { throw 'O MSI não foi gerado.' }
Copy-Item -LiteralPath $msi.FullName -Destination (Join-Path $artifacts 'CicaAgent.msi') -Force
$finalMsi = Join-Path $artifacts 'CicaAgent.msi'
Copy-Item -LiteralPath (Join-Path $root 'upgrade-active-queue.ps1') -Destination $artifacts -Force
$hash = Get-FileHash -Algorithm SHA256 -LiteralPath $finalMsi
$hash.Hash.ToLowerInvariant() + '  CicaAgent.msi' |
  Set-Content -LiteralPath (Join-Path $artifacts 'CicaAgent.msi.sha256') -Encoding ascii
@{ version = $Version; sha256 = $hash.Hash.ToLowerInvariant(); filename = 'CicaAgent.msi'; mcp_relay = [bool]$WithMcpRelay } |
  ConvertTo-Json | Set-Content -LiteralPath (Join-Path $artifacts 'release.json') -Encoding utf8
dotnet list (Join-Path $root 'src\Cica.Agent.Service\Cica.Agent.Service.csproj') package `
  --include-transitive --format json |
  Set-Content -LiteralPath (Join-Path $artifacts 'dependency-inventory.json') -Encoding utf8
if ($LASTEXITCODE -ne 0) { throw 'O inventário de dependências falhou.' }
$hash | Select-Object Algorithm, Hash, Path | Format-List
