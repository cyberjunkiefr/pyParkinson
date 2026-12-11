"""Génère parkinsonaide/installer/ParkinsonAide.ico à partir de icons/record.png (via Qt, sans Pillow)."""
import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication, QImage

here = Path(__file__).resolve().parent   # parkinsonaide/installer
root = here.parent.parent                # racine du projet
app = QGuiApplication(sys.argv)
img = QImage(str(root / "icons" / "record.png"))
img = img.scaled(256, 256, Qt.KeepAspectRatio, Qt.SmoothTransformation)
out = here / "ParkinsonAide.ico"
if not img.save(str(out), "ICO"):
    sys.exit("Impossible d'écrire l'icône")
print(out)
