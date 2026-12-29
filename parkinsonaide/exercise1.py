"""Exercice 1 : tenir le son « A » (partie 1), puis le monter (partie 2) ou le descendre (partie 3).

Déroulement (voir Docs/FD.md) : après « Démarrer », chaque répétition commence par un
compte à rebours de préparation (Field_Timer de -3 à 0, pas d'icône), puis le patient tient le
« A » pendant que l'icône de Field_Mode indique quoi faire. Field_Counter compte les répétitions.
Changer de partie, cliquer sur « Arrêter » ou quitter l'exercice arrête la série.
Pendant la tenue (Field_Timer > 0), le fond de Field_Timer devient vert si le niveau du micro
(Audio_Level) dépasse Audio_Treshold, orange sinon ; blanc le reste du temps.
Field_Level et Slider_Audio (Audio_Min à Audio_Max) affichent Audio_Level en continu pendant la série,
en vert au-dessus d'Audio_Treshold et en orange en dessous.
"""

from __future__ import annotations

from pathlib import Path
from typing import Callable

from PySide6.QtCore import QSize, Qt, QTimer
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QButtonGroup, QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QRadioButton,
    QSizePolicy, QVBoxLayout, QWidget,
)

from .audio import LevelMeter
from .i18n import tr
from .levelbar import AudioBar, level_state
from .settings import AUDIO_THRESHOLD

REPETITIONS = 10        # nombre de répétitions par série (Field_Counter va de 1 à 10)
PREP_SECONDS = 3        # Field_Timer commence à -3 : préparation, pas d'icône
HOLD_PART1 = 10         # partie 1 : « A » tenu de 1 à 10 s
SUSTAIN_PART23 = 1      # parties 2 et 3 : « A » tenu jusqu'à 1 s…
END_PART23 = 6          # …puis ton monté / descendu jusqu'à 6 s
TICK_MS = 1000
LEVEL_MS = 100          # rafraîchissement de la couleur selon Audio_Level

ICON_SUSTAIN = "Asustain.png"
ICON_UP = "AtoneUp.png"
ICON_DOWN = "AtoneDown.png"
ICON_SIZE = QSize(120, 72)

STYLE = """
QRadioButton#partRadio { color: #111; background: white; border: 3px solid #111;
    padding: 6px 18px; font-size: 20pt; font-weight: bold; spacing: 16px; }
QRadioButton#partRadio::indicator { width: 26px; height: 26px; border-radius: 15px;
    border: 3px solid #111; background: white; }
QRadioButton#partRadio::indicator:checked { background: #ffa500; }
QPushButton#startBtn { background: #00b294; color: #111; border: 5px solid #5b2a86;
    border-radius: 18px; font-size: 26pt; font-weight: bold; padding: 10px 18px; }
QPushButton#startBtn:hover { background: #10c7a6; }
QPushButton#startBtn:pressed { background: #009b80; }
QPushButton#startBtn[running="true"] { background: #e05050; }
QLabel#caption { color: #666; font-size: 11pt; }
QFrame#box[level="loud"] { background: #3cc35a; }
QFrame#box[level="quiet"] { background: #ffa500; }
QLabel#levelCaption { color: #111; font-size: 11pt; font-weight: bold; }
QLabel#levelValue { color: #111; }
"""


def end_timer(part: int) -> int:
    return HOLD_PART1 if part == 1 else END_PART23


def mode_icon(part: int, t: int) -> str | None:
    """Icône de Field_Mode pour la partie et la seconde (Field_Timer) données."""
    if t <= 0:
        return None
    if part == 1 or t <= SUSTAIN_PART23:
        return ICON_SUSTAIN
    return ICON_UP if part == 2 else ICON_DOWN


class Exercise1Widget(QWidget):
    def __init__(self, icons: Path, device: Callable[[], int | None] = lambda: None,
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.device = device    # renvoie l'index du micro choisi dans la fenêtre principale
        self.setStyleSheet(STYLE)
        self.pixmaps = {name: QPixmap(str(icons / name)).scaled(
            ICON_SIZE, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            for name in (ICON_SUSTAIN, ICON_UP, ICON_DOWN)}
        self.part = 0           # partie en cours, 0 = arrêté
        self.counter = 0        # Field_Counter
        self.t = 0              # Field_Timer
        self.timer = QTimer(self)
        self.timer.setInterval(TICK_MS)
        self.timer.timeout.connect(self._tick)
        self.meter = LevelMeter()
        self.level_timer = QTimer(self)
        self.level_timer.setInterval(LEVEL_MS)
        self.level_timer.timeout.connect(self._update_level)
        self._build()
        self._show()

    # ------------------------------------------------------------------ interface
    def _build(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(24)
        row = QHBoxLayout()
        row.setSpacing(30)

        # Radio_Button_Part + Start_Button_Part
        part_box = QFrame()
        part_box.setObjectName("box")
        lay = QHBoxLayout(part_box)
        lay.setContentsMargins(26, 20, 26, 20)
        lay.setSpacing(24)
        radios = QVBoxLayout()
        radios.setSpacing(0)
        self.part_group = QButtonGroup(self)
        self.radios: list[QRadioButton] = []
        for p in (1, 2, 3):
            rb = QRadioButton()
            rb.setObjectName("partRadio")
            rb.setCursor(Qt.PointingHandCursor)
            self.part_group.addButton(rb, p)
            self.radios.append(rb)
            radios.addWidget(rb)
        self.radios[0].setChecked(True)
        self.part_group.idToggled.connect(self._on_part_toggled)
        lay.addLayout(radios)
        self.btn_start = QPushButton()
        self.btn_start.setObjectName("startBtn")
        self.btn_start.setCursor(Qt.PointingHandCursor)
        self.btn_start.setMinimumSize(170, 110)
        self.btn_start.clicked.connect(self._on_start_clicked)
        lay.addWidget(self.btn_start, 0, Qt.AlignVCenter)
        part_box.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        part_box.setFixedHeight(230)
        row.addWidget(part_box, 0, Qt.AlignTop)

        # Field_Counter + Field_Mode
        counter_box, grid = self._small_box()
        self.counter_caption = self._caption()
        self.counter_label = self._number(40, bold=True)
        self.mode_label = QLabel()
        self.mode_label.setAlignment(Qt.AlignCenter)
        self.mode_label.setFixedSize(ICON_SIZE)
        grid.addWidget(self.counter_caption, 0, 0, Qt.AlignHCenter)
        grid.addWidget(self.counter_label, 1, 0, Qt.AlignHCenter)
        grid.addWidget(self.mode_label, 2, 0, Qt.AlignHCenter)
        right = QVBoxLayout()
        right.setSpacing(50)
        boxes = QHBoxLayout()
        boxes.setSpacing(30)
        boxes.addWidget(counter_box, 0, Qt.AlignTop)

        # Field_Timer
        timer_box, grid = self._small_box()
        self.timer_box = timer_box
        self.timer_caption = self._caption()
        self.timer_label = self._number(72, bold=True)
        grid.addWidget(self.timer_caption, 0, 0, Qt.AlignHCenter)
        grid.addWidget(self.timer_label, 1, 0, 2, 1, Qt.AlignCenter)

        boxes.addWidget(timer_box, 0, Qt.AlignTop)
        boxes.addStretch(1)
        right.addLayout(boxes)

        # Slider_Audio (indicateur, non réglable) + Field_Level, sous Field_Counter et Field_Timer
        meter_row = QHBoxLayout()
        meter_row.setSpacing(16)
        self.slider_audio = AudioBar(AUDIO_THRESHOLD)
        self.slider_audio.setFixedSize(430, 50)
        meter_row.addWidget(self.slider_audio, 0, Qt.AlignVCenter)
        level_col = QVBoxLayout()
        level_col.setSpacing(0)
        self.level_caption = QLabel()
        self.level_caption.setObjectName("levelCaption")
        self.level_label = self._number(20, bold=True)
        self.level_label.setObjectName("levelValue")
        self.level_label.setMinimumWidth(self.level_label.fontMetrics().horizontalAdvance("0.000") + 12)
        level_col.addWidget(self.level_caption, 0, Qt.AlignHCenter)
        level_col.addWidget(self.level_label, 0, Qt.AlignHCenter)
        meter_row.addLayout(level_col)
        meter_row.addStretch(1)
        right.addLayout(meter_row)
        right.addStretch(1)
        row.addLayout(right)
        row.addStretch(1)
        root.addLayout(row)

        # Field_Txt1 : cadre « tipsBox » (style défini dans gui.py, comme dans l'exercice 2)
        tips_box = QFrame()
        tips_box.setObjectName("tipsBox")
        tips_lay = QVBoxLayout(tips_box)
        tips_lay.setContentsMargins(30, 22, 30, 22)
        self.tips_label = QLabel()
        self.tips_label.setWordWrap(True)
        self.tips_label.setTextFormat(Qt.RichText)
        f = self.tips_label.font()
        f.setPointSize(13)
        self.tips_label.setFont(f)
        tips_lay.addWidget(self.tips_label)
        root.addWidget(tips_box)
        root.addStretch(1)

    @staticmethod
    def _small_box() -> tuple[QFrame, QGridLayout]:
        frame = QFrame()
        frame.setObjectName("box")
        frame.setFixedSize(200, 230)
        grid = QGridLayout(frame)
        grid.setContentsMargins(12, 10, 12, 10)
        return frame, grid

    @staticmethod
    def _caption() -> QLabel:
        lab = QLabel()
        lab.setObjectName("caption")
        return lab

    @staticmethod
    def _number(point_size: int, bold: bool = False) -> QLabel:
        lab = QLabel()
        lab.setAlignment(Qt.AlignCenter)
        lab.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
        f = lab.font()
        f.setPointSize(point_size)
        f.setBold(bold)
        lab.setFont(f)
        return lab

    def retranslate(self) -> None:
        for p, rb in enumerate(self.radios, start=1):
            rb.setText(tr("ex1_part", p=p))
        self.counter_caption.setText(tr("ex1_counter"))
        self.timer_caption.setText(tr("ex1_timer"))
        self.level_caption.setText(tr("ex1_level"))
        self.tips_label.setText(tr("ex1_tips"))
        self._show()

    @property
    def threshold(self) -> float:
        """Audio_Treshold, réglé par la fenêtre principale ; déplace aussi le repère de Slider_Audio."""
        return self.slider_audio.threshold

    @threshold.setter
    def threshold(self, value: float) -> None:
        self.slider_audio.threshold = value
        self._update_level()

    def set_level_range(self, minimum: float, maximum: float) -> None:
        """Slider_Audio va de Audio_Min à Audio_Max."""
        self.slider_audio.set_range(minimum, maximum)

    # ------------------------------------------------------------------ déroulement
    def running(self) -> bool:
        return self.part != 0

    def _on_start_clicked(self) -> None:
        if self.running():
            self.stop()
        else:
            self.start(self.part_group.checkedId())

    def _on_part_toggled(self, part_id: int, checked: bool) -> None:
        # « if Part <> n: break » : choisir une autre partie arrête la série en cours.
        if checked and self.running() and part_id != self.part:
            self.stop()

    def start(self, part: int) -> None:
        if part not in (1, 2, 3):
            return
        self.part = part
        self.counter = 1
        self.t = -PREP_SECONDS
        self.timer.start()
        self.meter.start(self.device())
        self.level_timer.start()
        self._show()

    def stop(self) -> None:
        self.timer.stop()
        self.level_timer.stop()
        self.meter.stop()
        self.part = 0
        self.counter = 0
        self.t = 0
        self._show()

    def _tick(self) -> None:
        self.t += 1
        if self.t > end_timer(self.part):
            self.counter += 1
            if self.counter > REPETITIONS:
                self.stop()
                return
            self.t = -PREP_SECONDS
        self._show()

    def _show(self) -> None:
        running = self.running()
        self.btn_start.setText(tr("ex1_stop") if running else tr("ex1_start"))
        self.btn_start.setProperty("running", running)
        self.btn_start.style().polish(self.btn_start)
        self.counter_label.setText(f"{self.counter:02d}")
        # Préparation (-3 … 0) : compte à rebours en rouge ; ensuite les secondes de tenue.
        color = "red" if running and self.t <= 0 else "#111"
        self.timer_label.setText(f"<span style='color:{color}'>{self.t:02d}</span>")
        icon = mode_icon(self.part, self.t) if running else None
        if icon is None:
            self.mode_label.clear()
        else:
            self.mode_label.setPixmap(self.pixmaps[icon])
        self._update_level()

    def _update_level(self) -> None:
        """Field_Level et Slider_Audio = Audio_Level (vert au-dessus d'Audio_Treshold, orange en dessous).

        Le fond de Field_Timer prend la même couleur, mais seulement pendant la tenue (Field_Timer > 0).
        """
        level = self.meter.level if self.running() else None
        self.level_label.setText("-" if level is None else f"{level:.3f}")
        self.slider_audio.show_level(level)
        state = level_state(level, self.threshold) if self.t > 0 else ""
        if self.timer_box.property("level") != state:
            self.timer_box.setProperty("level", state)
            self.timer_box.style().polish(self.timer_box)
