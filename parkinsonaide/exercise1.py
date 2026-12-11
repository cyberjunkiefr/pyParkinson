"""Exercice 1 : tenir le son « A » (partie 1), puis le monter (partie 2) ou le descendre (partie 3).

Déroulement (voir Docs/FD.md) : après « Démarrer », chaque répétition commence par un
compte à rebours de préparation (Field_Timer de -3 à 0, pas d'icône), puis le patient tient le
« A » pendant que l'icône de Field_Mode indique quoi faire. Field_Counter compte les répétitions.
Changer de partie, cliquer sur « Arrêter » ou quitter l'exercice arrête la série.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QSize, Qt, QTimer
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QButtonGroup, QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QRadioButton,
    QSizePolicy, QVBoxLayout, QWidget,
)

from .i18n import tr

REPETITIONS = 10        # nombre de répétitions par série (Field_Counter va de 1 à 10)
PREP_SECONDS = 3        # Field_Timer commence à -3 : préparation, pas d'icône
HOLD_PART1 = 10         # partie 1 : « A » tenu de 1 à 10 s
SUSTAIN_PART23 = 1      # parties 2 et 3 : « A » tenu jusqu'à 1 s…
END_PART23 = 6          # …puis ton monté / descendu jusqu'à 6 s
TICK_MS = 1000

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
QLabel#exTips { color: white; font-weight: bold; }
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
    def __init__(self, icons: Path, parent: QWidget | None = None) -> None:
        super().__init__(parent)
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
        row.addWidget(part_box)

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
        row.addWidget(counter_box)

        # Field_Timer
        timer_box, grid = self._small_box()
        self.timer_caption = self._caption()
        self.timer_label = self._number(56)
        grid.addWidget(self.timer_caption, 0, 0, Qt.AlignHCenter)
        grid.addWidget(self.timer_label, 1, 0, 2, 1, Qt.AlignCenter)
        row.addWidget(timer_box)
        row.addStretch(1)
        root.addLayout(row)

        self.tips_label = QLabel()
        self.tips_label.setObjectName("exTips")
        self.tips_label.setWordWrap(True)
        self.tips_label.setTextFormat(Qt.RichText)
        f = self.tips_label.font()
        f.setPointSize(13)
        self.tips_label.setFont(f)
        root.addWidget(self.tips_label)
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
        self.tips_label.setText(tr("ex1_tips"))
        self._show()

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
        self._show()

    def stop(self) -> None:
        self.timer.stop()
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
        # Préparation (-3 … 0) : compte à rebours en gris ; ensuite les secondes de tenue.
        color = "#999" if running and self.t <= 0 else "#111"
        self.timer_label.setText(f"<span style='color:{color}'>{abs(self.t):02d}</span>")
        icon = mode_icon(self.part, self.t) if running else None
        if icon is None:
            self.mode_label.clear()
        else:
            self.mode_label.setPixmap(self.pixmaps[icon])
