# Construit dist\ParkinsonAide-Setup-<version>.exe
# Prérequis : .venv avec requirements.txt + pyinstaller ; Inno Setup 6 (winget install JRSoftware.InnoSetup)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
$py = Join-Path $root ".venv\Scripts\python.exe"

$version = & $py -c "import parkinsonaide; print(parkinsonaide.__version__)"
Write-Host "ParkinsonAide $version"

& $py installer\make_icon.py
& $py -m PyInstaller installer\ParkinsonAide.spec --noconfirm --distpath dist --workpath build
if ($LASTEXITCODE) { throw "PyInstaller a échoué" }

$iscc = @(
    "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe",
    "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
    "$env:ProgramFiles\Inno Setup 6\ISCC.exe"
) | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $iscc) { throw "Inno Setup 6 introuvable (winget install JRSoftware.InnoSetup)" }

& $iscc "/DAppVersion=$version" installer\ParkinsonAide.iss
if ($LASTEXITCODE) { throw "Inno Setup a échoué" }
Get-Item "dist\ParkinsonAide-Setup-$version.exe"
