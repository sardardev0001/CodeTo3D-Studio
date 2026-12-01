$ErrorActionPreference='Stop'
Set-Location (Join-Path $PSScriptRoot '..\..\apps\desktop')
& npm.cmd start
exit $LASTEXITCODE
