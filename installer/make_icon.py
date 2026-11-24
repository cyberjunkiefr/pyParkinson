"""Génère installer/ParkinsonAide.ico à partir de icons/record.png (via Qt, sans Pillow)."""
import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication, QImage

root = Path(__file__).resolve().parent.parent
app = QGuiApplication(sys.argv)
img = QImage(str(root / "icons" / "record.png"))
img = img.scaled(256, 256, Qt.KeepAspectRatio, Qt.SmoothTransformation)
out = root / "installer" / "ParkinsonAide.ico"
if not img.save(str(out), "ICO"):
    sys.exit("Impossible d'écrire l'icône")
print(out)
