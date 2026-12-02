#requires -Version 5.1
<#
Monta a pasta do repasse MCP (D-447) que o MSI leva em `CICA Agent\McpRelay`:

  McpRelay\python\python.exe            Python gerenciado do uv, versão fixa (o uv confere o hash)
  McpRelay\python\Lib\site-packages\    dependências do uv.lock com --require-hashes, só binários,
                                        e a roda do dominio-mcp construída neste mesmo commit

O serviço .NET roda `python.exe -I -m dominio_mcp relay-job`. Nada aqui baixa sem conferência:
o Python vem do catálogo do próprio uv (com SHA-256 embutido) e cada roda tem hash no uv.lock.
#>
[CmdletBinding()]
param(
  [Parameter(Mandatory = $true)][string]$Output,
  [ValidatePattern('^\d+\.\d+\.\d+$')][string]$PythonVersion = '3.12.13'
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$project = Join-Path $root 'dominio-mcp'
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) { throw 'O uv é necessário para montar o repasse MCP.' }
if (-not (Test-Path -LiteralPath (Join-Path $project 'uv.lock') -PathType Leaf)) { throw 'dominio-mcp/uv.lock ausente.' }

$Output = [IO.Path]::GetFullPath($Output)
if (Test-Path -LiteralPath $Output) { Remove-Item -LiteralPath $Output -Recurse -Force }
$work = Join-Path ([IO.Path]::GetTempPath()) ('cica-mcp-relay-' + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force -Path $work, $Output | Out-Null
try {
  $interpreters = Join-Path $work 'interpreters'
  uv python install $PythonVersion --install-dir $interpreters
  if ($LASTEXITCODE -ne 0) { throw 'O uv não instalou o Python do repasse.' }
  $installed = Get-ChildItem -LiteralPath $interpreters -Directory |
    Where-Object { $_.Name -like "cpython-$PythonVersion-windows-x86_64-*" } |
    Select-Object -First 1
  if (-not $installed) { throw "Python $PythonVersion x64 não encontrado em $interpreters." }
  $python = Join-Path $Output 'python'
  Move-Item -LiteralPath $installed.FullName -Destination $python
  $pythonExe = Join-Path $python 'python.exe'
  if (-not (Test-Path -LiteralPath $pythonExe -PathType Leaf)) { throw 'python.exe ausente no Python do repasse.' }

  # Dependências exatamente as do uv.lock, com hash; a roda do projeto vem do mesmo commit.
  $requirements = Join-Path $work 'requirements.txt'
  uv export --project $project --frozen --no-dev --no-emit-project --no-header --output-file $requirements
  if ($LASTEXITCODE -ne 0) { throw 'A exportação das dependências travadas falhou.' }
  $dist = Join-Path $work 'dist'
  uv build --project $project --wheel --out-dir $dist
  if ($LASTEXITCODE -ne 0) { throw 'A construção da roda do dominio-mcp falhou.' }
  $wheel = Get-ChildItem -LiteralPath $dist -Filter 'dominio_mcp-*.whl' | Select-Object -First 1
  if (-not $wheel) { throw 'Roda do dominio-mcp não gerada.' }

  $sitePackages = Join-Path $python 'Lib\site-packages'
  uv pip install --python $pythonExe --target $sitePackages --require-hashes --only-binary ':all:' --compile-bytecode `
    --no-deps -r $requirements
  if ($LASTEXITCODE -ne 0) { throw 'A instalação das dependências travadas falhou.' }
  uv pip install --python $pythonExe --target $sitePackages --no-deps --no-index --compile-bytecode $wheel.FullName
  if ($LASTEXITCODE -ne 0) { throw 'A instalação do dominio-mcp falhou.' }

  # Prova mínima: importa com -I (como o serviço) e responde a versão.
  $version = & $pythonExe -I -m dominio_mcp version
  if ($LASTEXITCODE -ne 0 -or -not $version) { throw 'O dominio-mcp embutido não respondeu.' }
  Write-Host "Repasse MCP montado: dominio-mcp $version, Python $PythonVersion em $python"
}
finally {
  Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue
}
