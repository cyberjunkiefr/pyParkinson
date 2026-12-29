# -*- mode: python ; coding: utf-8 -*-
# Construction : .venv\Scripts\pyinstaller parkinsonaide\installer\ParkinsonAide.spec --noconfirm
# Version CPU : les bibliothèques NVIDIA (~2 Go) ne sont pas incluses ; le modèle Whisper
# est téléchargé au premier lancement.
from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files, collect_dynamic_libs

here = Path(SPECPATH)          # parkinsonaide/installer
root = here.parent.parent      # racine du projet

datas = [
    (str(root / "icons"), "icons"),
    (str(root / "pictures" / "Designer.jpeg"), "pictures"),      # écran Donation
    (str(root / "phrases" / "phrases_exemple.txt"), "phrases"),
    (str(root / "phrases" / "zinnen_voorbeeld.txt"), "phrases"),
    (str(root / "phrases" / "beispielsaetze.txt"), "phrases"),
    (str(root / "phrases" / "example_phrases.txt"), "phrases"),
]
# Aide → Guide d'utilisation
datas += [(str(root / "guide" / f"GUIDE_{lang}.md"), "guide") for lang in ("FR", "NL", "DE", "EN")]
# Aide → Manuel
datas += [(str(root / f"README_{lang}.md"), ".") for lang in ("FR", "NL", "DE", "EN")]
datas += collect_data_files("faster_whisper")      # modèle VAD silero (onnx)
datas += collect_data_files("libusb_package")
binaries = collect_dynamic_libs("ctranslate2") + collect_dynamic_libs("libusb_package")

a = Analysis(
    [str(here / "launch.py")],
    pathex=[str(root)],
    binaries=binaries,
    datas=datas,
    hiddenimports=["parkinsonaide"],
    excludes=[
        "nvidia", "torch", "tkinter", "matplotlib",
        "PySide6.QtWebEngineCore", "PySide6.QtWebEngineWidgets", "PySide6.QtWebEngineQuick",
        "PySide6.QtPdf", "PySide6.QtPdfWidgets", "PySide6.Qt3DCore", "PySide6.QtQuick",
        "PySide6.QtQml", "PySide6.QtCharts", "PySide6.QtDataVisualization", "PySide6.QtMultimedia",
    ],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, [],
    exclude_binaries=True,
    name="ParkinsonAide",
    console=False,
    icon=str(here / "ParkinsonAide.ico"),
)
coll = COLLECT(exe, a.binaries, a.datas, name="ParkinsonAide")
