"""Slider_Audio : indicateur du niveau du micro (Audio_Level), partagé par les exercices 1 et 2.

La barre va de Audio_Min à Audio_Max (Réglages → Audio) ; elle se remplit en vert au-dessus
d'Audio_Treshold et en orange en dessous, et un repère vertical noir indique où se trouve Audio_Treshold.
"""

from __future__ import annotations

from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QProgressBar, QWidget

from .settings import AUDIO_MAX, AUDIO_MIN

SLIDER_STEPS = 1000     # résolution de Slider_Audio
COLOR_LOUD = "#3cc35a"  # Audio_Level > Audio_Treshold
COLOR_QUIET = "#ffa500"  # Audio_Level <= Audio_Treshold


def level_state(level: float | None, threshold: float) -> str:
    """« loud », « quiet », ou « » quand le micro n'est pas mesuré."""
    if level is None:
        return ""
    return "loud" if level > threshold else "quiet"


class AudioBar(QProgressBar):
    def __init__(self, threshold: float, border: int = 6, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._threshold = threshold
        self._min = AUDIO_MIN
        self._max = AUDIO_MAX
        self._border = border
        self.setRange(0, SLIDER_STEPS)
        self.setTextVisible(False)
        self.setStyleSheet(f"""
            QProgressBar {{ background: white; border: {border}px solid #5b2a86;
                border-radius: {2 * border}px; }}
            QProgressBar::chunk {{ background: white; }}
            QProgressBar[level="loud"]::chunk {{ background: {COLOR_LOUD}; }}
            QProgressBar[level="quiet"]::chunk {{ background: {COLOR_QUIET}; }}
        """)

    @property
    def threshold(self) -> float:
        return self._threshold

    @threshold.setter
    def threshold(self, value: float) -> None:
        self._threshold = value
        self.update()

    def set_range(self, minimum: float, maximum: float) -> None:
        """Slider_Audio va de Audio_Min à Audio_Max."""
        if maximum > minimum:
            self._min, self._max = minimum, maximum
            self.update()

    def _fraction(self, value: float) -> float:
        return min(max((value - self._min) / (self._max - self._min), 0.0), 1.0)

    def show_level(self, level: float | None) -> None:
        """Slider_Audio.Value = Audio_Level, avec la couleur selon Audio_Treshold (vide si None)."""
        self.setValue(0 if level is None else round(self._fraction(level) * SLIDER_STEPS))
        state = level_state(level, self._threshold)
        if self.property("level") != state:
            self.setProperty("level", state)
            self.style().polish(self)

    def paintEvent(self, event) -> None:  # noqa: N802
        super().paintEvent(event)
        b = self._border
        inner = self.rect().adjusted(b, b, -b, -b)
        x = inner.left() + round(self._fraction(self._threshold) * inner.width())
        painter = QPainter(self)
        painter.setPen(QPen(QColor("#111"), max(3, b - 2)))
        painter.drawLine(x, inner.top(), x, inner.bottom())
        painter.end()
