# Construit dist\ParkinsonAide-Setup-<version>.exe
# Lancer depuis n'importe où : powershell -ExecutionPolicy Bypass -File parkinsonaide\installer\build.ps1
# Prérequis : .venv avec requirements.txt + pyinstaller ; Inno Setup 6 (winget install JRSoftware.InnoSetup)
$ErrorActionPreference = "Stop"
$here = $PSScriptRoot                                   # parkinsonaide\installer
$root = Split-Path -Parent (Split-Path -Parent $here)   # racine du projet
Set-Location $root
$py = Join-Path $root ".venv\Scripts\python.exe"

$version = & $py -c "import parkinsonaide; print(parkinsonaide.__version__)"
Write-Host "ParkinsonAide $version"

& $py (Join-Path $here "make_icon.py")
if ($LASTEXITCODE) { throw "Création de l'icône échouée" }
& $py -m PyInstaller (Join-Path $here "ParkinsonAide.spec") --noconfirm --distpath dist --workpath build
if ($LASTEXITCODE) { throw "PyInstaller a échoué" }

$iscc = @(
    "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe",
    "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
    "$env:ProgramFiles\Inno Setup 6\ISCC.exe"
) | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $iscc) { throw "Inno Setup 6 introuvable (winget install JRSoftware.InnoSetup)" }

& $iscc "/DAppVersion=$version" (Join-Path $here "ParkinsonAide.iss")
if ($LASTEXITCODE) { throw "Inno Setup a échoué" }
Get-Item "dist\ParkinsonAide-Setup-$version.exe"
