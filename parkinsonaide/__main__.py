import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from . import i18n
from .gui import MainWindow
from .settings import Settings


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("ParkinsonAide")
    # Interface toujours claire (lisibilité), même si Windows est en mode sombre.
    app.setStyle("Fusion")
    try:
        app.styleHints().setColorScheme(Qt.ColorScheme.Light)
    except AttributeError:
        pass
    i18n.set_language(Settings.load().language)
    win = MainWindow()
    win.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
