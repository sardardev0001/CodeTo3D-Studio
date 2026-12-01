param([switch]$WithStudio, [switch]$WithDesktop)
$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Set-Location $Root
function Run([string]$Exe, [string[]]$Arguments) { & $Exe @Arguments; if ($LASTEXITCODE -ne 0) { throw "$Exe failed: $LASTEXITCODE" } }
$Python = Join-Path $Root '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $Python)) {
    $py = Get-Command py.exe -ErrorAction SilentlyContinue
    if ($py) { Run $py.Source @('-3','-m','venv','.venv') } else { Run 'python.exe' @('-m','venv','.venv') }
}
Run $Python @('-m','pip','install','-e','.[dev]')
if ($WithStudio -or $WithDesktop) {
    if (-not (Get-Command npm.cmd -ErrorAction SilentlyContinue)) { throw 'Install Node.js 22 LTS first.' }
    Push-Location (Join-Path $Root 'apps\studio')
    try { Run 'npm.cmd' @('install','--no-audit','--no-fund'); Run 'npm.cmd' @('run','typecheck'); Run 'npm.cmd' @('run','build') } finally { Pop-Location }
}
if ($WithDesktop) {
    Push-Location (Join-Path $Root 'apps\desktop')
    try { Run 'npm.cmd' @('install','--no-audit','--no-fund') } finally { Pop-Location }
}
Write-Host 'Setup finished. Run scripts\windows\start.ps1 or start-desktop.ps1.' -ForegroundColor Green
