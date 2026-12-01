# Explicit release build. Creates new build outputs, never removes user workspaces.
$ErrorActionPreference='Stop'
$Root=(Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Set-Location $Root
$Python=Join-Path $Root '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $Python)) { throw 'Run setup.ps1 -WithDesktop first.' }
& $Python -m pytest -q; if($LASTEXITCODE){throw 'Tests failed'}
& $Python -m pip install 'pyinstaller==6.16.0'; if($LASTEXITCODE){throw 'PyInstaller install failed'}
$Stage=Join-Path $Root 'release-runtime'
if(Test-Path -LiteralPath $Stage){throw 'release-runtime exists. Archive or rename it yourself before another build.'}
New-Item -ItemType Directory -Path $Stage | Out-Null
& $Python -m PyInstaller --noconfirm --onedir --name codeto3d-core --distpath $Stage --paths (Join-Path $Root 'src') --collect-data codeto3d --add-data ((Join-Path $Root 'src\codeto3d\geometry.py') + ';codeto3d') --add-data ((Join-Path $Root 'src\codeto3d\__init__.py') + ';codeto3d') --hidden-import uvicorn.logging --hidden-import uvicorn.loops.auto --hidden-import uvicorn.protocols.http.auto --hidden-import uvicorn.protocols.websockets.auto --hidden-import uvicorn.lifespan.on scripts/core-entry.py
if($LASTEXITCODE){throw 'Core bundle failed'}
# Native scripts need a real Python interpreter; packaging preserves a Python dependency.
# CODETO3D_NATIVE_PYTHON can point to a real local Python in the installed environment.
if(Test-Path (Join-Path $Root 'apps\studio\out')){Copy-Item (Join-Path $Root 'apps\studio\out') (Join-Path $Stage 'studio') -Recurse}
if(Test-Path (Join-Path $Root 'apps\studio\node_modules\monaco-editor\min')){Copy-Item (Join-Path $Root 'apps\studio\node_modules\monaco-editor\min') (Join-Path $Stage 'monaco') -Recurse}
Push-Location (Join-Path $Root 'apps\desktop')
try { & npm.cmd run dist; if($LASTEXITCODE){throw 'Desktop packaging failed'} } finally { Pop-Location }
Write-Host 'Candidate installers built; verify on a clean Windows machine before release.'
