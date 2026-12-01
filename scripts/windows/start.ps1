param([string]$Workspace = (Join-Path $HOME 'CodeTo3D\Projects'), [int]$Port = 8765)
$ErrorActionPreference='Stop'
$Root=(Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$Python=Join-Path $Root '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $Python)) { throw 'Run setup.ps1 first.' }
Set-Location $Root
& $Python -m codeto3d.cli --workspace $Workspace --port $Port
exit $LASTEXITCODE
