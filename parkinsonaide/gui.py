"""Fenêtre principale de ParkinsonAide."""

from __future__ import annotations

import html
import re
import shutil
import sys
import threading
from dataclasses import dataclass
from pathlib import Path

from PySide6.QtCore import QEvent, QObject, QSize, QStandardPaths, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import (
    QAction, QActionGroup, QDesktopServices, QIcon, QImage, QKeySequence, QPixmap,
)
from PySide6.QtWidgets import (
    QButtonGroup, QDialog, QDialogButtonBox, QDoubleSpinBox, QFileDialog, QFormLayout, QFrame, QGridLayout,
    QHBoxLayout, QLabel,
    QMainWindow, QMenu, QMessageBox, QPlainTextEdit, QPushButton, QSizePolicy, QStackedWidget,
    QTextBrowser, QVBoxLayout, QWidget,
)

from . import audio, i18n, xvf3800
from .exercise1 import Exercise1Widget
from .i18n import tr
from .levelbar import AudioBar
from .phrases import DEFAULT_PHRASES, PhraseFile
from .scoring import ScoreResult, score_words, token_status
from .settings import Settings, app_dir
from .stt import SpeechToText

ROOT = Path(__file__).resolve().parent.parent
ICONS = ROOT / "icons"
CONTACT_EMAIL = "info@jaspersengineering.fr"
PROJECT_URL = "https://github.com/cyberjunkiefr/pyParkinson"
DONATION_URL = "https://ko-fi.com/s/7222b36c71"   # ouverte par « Faire un don »
# Page du microphone (lien affilié), attachée à chaque « ReSpeaker XVF3800 » d'À propos et du manuel.
MIC_URL = ("https://www.seeedstudio.com/ReSpeaker-XVF3800-USB-4-Mic-Array-With-Case-p-6490.html"
           "?sensecap_affiliate=dtqnYzt&referring_service=link")
MIC_NAME = re.compile(r"ReSpeaker\s+XVF3800")
DONATION_FILE = "Donation.Done"
DONATION_PICTURE = ROOT / "pictures" / "Designer.jpeg"
FROZEN = getattr(sys, "frozen", False)


def phrases_dir() -> Path:
    """Dossier des fichiers de phrases : le projet en développement, Documents une fois installé
    (le dossier d'installation n'est pas forcément modifiable)."""
    if not FROZEN:
        return ROOT / "phrases"
    d = Path.home() / "Documents" / "ParkinsonAide"
    d.mkdir(parents=True, exist_ok=True)
    return d


def donation_file_found() -> bool:
    """Donation.Done, envoyé après un don : dans Documents\\ParkinsonAide ou directement dans Documents.
    Documents peut être redirigé (OneDrive), d'où les deux emplacements possibles."""
    docs = {Path.home() / "Documents",
            Path(QStandardPaths.writableLocation(QStandardPaths.DocumentsLocation))}
    return any((d / sub / DONATION_FILE).is_file() for d in docs for sub in ("ParkinsonAide", ""))


LAST_RECORDING = app_dir() / "derniere_prise.wav"
STOP_DELAY_MS = 500
LEVEL_MS = 100      # rafraîchissement de Field_Level / Slider_Audio pendant l'enregistrement
NB_FIELDS = 6
MODEL_SIZES = ["tiny", "base", "small", "medium", "large-v3"]

# Touches du clavier : ← enregistrer (maintenir), → écouter, ↓ phrase précédente, ↑ phrase suivante.
KEY_RECORD = Qt.Key_Left
KEY_PLAY = Qt.Key_Right
KEY_DOWN = Qt.Key_Down
KEY_UP = Qt.Key_Up

COLOR_OK = "#1b8a3a"
COLOR_PARTIAL = "#d07a00"
COLOR_MISS = "#c62828"

STYLE = """
QMainWindow, #central, QDialog#aboutDialog { background: #a6a6a6; }
QLabel#aboutContact { color: #111; }
QFrame#box { background: white; border: 4px solid #5b2a86; border-radius: 14px; }
QFrame#scoreBox { background: white; border: 6px solid #1f9e3a; border-radius: 14px; }
QFrame#box QLabel, QFrame#scoreBox QLabel { color: #111; background: transparent; border: none; }
QFrame#tipsBox { background: #e0ccfa; border: 4px solid #5b2a86; border-radius: 14px; }
QFrame#tipsBox QLabel { color: #111; background: transparent; border: none; }
QPushButton#iconBtn { border: none; background: transparent; border-radius: 10px; padding: 2px; }
QPushButton#iconBtn:hover { background: #eee6f5; }
QPushButton#iconBtn:pressed { background: #d9c8ea; }
QPushButton#iconBtn:disabled { background: transparent; }
QPushButton#recordBtn { border: none; background: transparent; border-radius: 10px; padding: 2px; }
QPushButton#recordBtn[recording="true"] { background: #ffd0d0; }
QPushButton#donateBtn { background: #ffcc66; color: black; border: 6px solid #6b4a08; border-radius: 14px;
    padding: 8px 24px; font-size: 18pt; font-weight: bold; }
QPushButton#donateBtn:hover { background: #ffd98c; }
QPushButton#exBtn { border: none; background: transparent; color: #111; border-radius: 8px;
    padding: 4px 28px; font-size: 26pt; font-weight: bold; }
QPushButton#exBtn:hover { background: #b8b8b8; }
QPushButton#exBtn:checked { background: #e5f500; text-decoration: underline; }
"""


@dataclass
class PhraseResult:
    text: str
    result: ScoreResult


class Worker(QObject):
    """Exécute les tâches longues hors du fil de l'interface et renvoie le résultat par signal."""
    model_loaded = Signal(str)               # message d'erreur, vide si OK
    transcribed = Signal(int, str, str)      # index de phrase, texte reconnu, erreur


def make_box(object_name: str = "box") -> tuple[QFrame, QHBoxLayout]:
    frame = QFrame()
    frame.setObjectName(object_name)
    lay = QHBoxLayout(frame)
    lay.setContentsMargins(22, 12, 14, 12)
    frame.setMinimumHeight(70)
    return frame, lay


def make_label(point_size: int) -> QLabel:
    lab = QLabel()
    lab.setWordWrap(True)
    lab.setTextFormat(Qt.RichText)
    lab.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    lab.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
    f = lab.font()
    f.setPointSize(point_size)
    lab.setFont(f)
    return lab


class EditPhrasesDialog(QDialog):
    def __init__(self, phrases: list[str], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(tr("edit_title"))
        self.resize(760, 560)
        lay = QVBoxLayout(self)
        lay.addWidget(QLabel(tr("edit_hint")))
        self.editor = QPlainTextEdit("\n".join(phrases))
        f = self.editor.font()
        f.setPointSize(13)
        self.editor.setFont(f)
        lay.addWidget(self.editor)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Ok).setText(tr("ok"))
        buttons.button(QDialogButtonBox.Cancel).setText(tr("cancel"))
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        lay.addWidget(buttons)

    def phrases(self) -> list[str]:
        return self.editor.toPlainText().splitlines()


class AudioDialog(QDialog):
    """Réglages → Audio : Audio_Treshold, Audio_Min, Audio_Max et Audio_Gain (enregistrés)."""

    def __init__(self, settings: Settings, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(tr("audio_title"))
        form = QFormLayout(self)

        def spin(value: float, maximum: float, decimals: int, step: float) -> QDoubleSpinBox:
            sb = QDoubleSpinBox()
            sb.setRange(0.0, maximum)
            sb.setDecimals(decimals)
            sb.setSingleStep(step)
            sb.setValue(value)
            sb.setMinimumWidth(140)
            return sb

        self.threshold = spin(settings.audio_threshold, 1.0, 3, 0.005)
        self.threshold.setToolTip(tr("audio_threshold_tip"))
        self.minimum = spin(settings.audio_min, 1.0, 3, 0.005)
        self.maximum = spin(settings.audio_max, 1.0, 3, 0.005)
        self.gain = spin(settings.audio_gain, 1000.0, 2, 1.0)
        self.gain.setToolTip(tr("audio_gain_tip"))
        form.addRow(tr("audio_threshold"), self.threshold)
        form.addRow(tr("audio_min"), self.minimum)
        form.addRow(tr("audio_max"), self.maximum)
        form.addRow(tr("audio_gain"), self.gain)
        self.error = QLabel()
        self.error.setStyleSheet(f"color: {COLOR_MISS};")
        form.addRow(self.error)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Ok).setText(tr("ok"))
        buttons.button(QDialogButtonBox.Cancel).setText(tr("cancel"))
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        form.addRow(buttons)

    def accept(self) -> None:
        if self.maximum.value() <= self.minimum.value():
            self.error.setText(tr("audio_range_error"))
            return
        super().accept()


class AboutDialog(QDialog):
    """Aide → À propos : logo, contact et Field_TxtAbout (voir pictures/GUIabout.jpg)."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("aboutDialog")
        self.setWindowTitle(tr("about_title"))
        self.setStyleSheet(STYLE)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 20, 20, 20)
        lay.setSpacing(20)

        top = QHBoxLayout()
        top.setSpacing(22)
        logo = QLabel()
        logo.setPixmap(QPixmap(str(ICONS / "logo.png")))
        top.addWidget(logo, 0, Qt.AlignTop)
        contact = make_label(12)
        contact.setObjectName("aboutContact")
        contact.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        contact.setText(
            f"<a style='color:#111; text-decoration:none; font-size:15pt; font-weight:bold' "
            f"href='mailto:{CONTACT_EMAIL}'>{CONTACT_EMAIL}</a><br>"
            f"<a style='color:#111; text-decoration:none' href='{PROJECT_URL}'>{PROJECT_URL}</a>")
        contact.setOpenExternalLinks(True)
        top.addWidget(contact, 1)
        lay.addLayout(top)

        frame, box = make_box("tipsBox")
        text = make_label(11)
        about = MIC_NAME.sub(lambda m: f"<a href='{html.escape(MIC_URL)}'>{m[0]}</a>", tr("about"))
        text.setText(f"{tr('about_title')}<br><br>{about}<br><small>{tr('affiliate_note')}</small>")
        text.setOpenExternalLinks(True)
        box.addWidget(text)
        lay.addWidget(frame)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok)
        buttons.button(QDialogButtonBox.Ok).setText(tr("ok"))
        buttons.accepted.connect(self.accept)
        lay.addWidget(buttons)
        self.setFixedWidth(600)


class GuideDialog(QDialog):
    """Document Markdown dans la langue courante (fenêtre non modale) :
    Aide → Guide d'utilisation (guide/GUIDE_XX.md) ou Aide → Manuel (README_XX.md)."""

    def __init__(self, prefix: str, title_key: str, error_key: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.prefix = prefix          # chemin sans « _XX.md », relatif à ROOT
        self.title_key = title_key
        self.error_key = error_key
        self.resize(1000, 750)
        self.browser = QTextBrowser()
        self.browser.setOpenLinks(False)
        self.browser.anchorClicked.connect(self._open_link)
        font = self.browser.font()
        font.setPointSize(12)
        self.browser.setFont(font)
        lay = QVBoxLayout(self)
        lay.addWidget(self.browser)

    def load(self, lang: str) -> None:
        """Charge le document ; OSError si le fichier est introuvable."""
        text = (ROOT / f"{self.prefix}_{lang.upper()}.md").read_text(encoding="utf-8")
        self.setWindowTitle(tr(self.title_key))
        linked, count = MIC_NAME.subn(lambda m: f"[{m[0]}]({MIC_URL})", text)
        if count:       # mention du lien affilié en tête du document
            linked = f"*{tr('affiliate_note')}*\n\n{linked}"
        self.browser.setMarkdown(linked)

    def _open_link(self, url: QUrl) -> None:
        if url.scheme():
            QDesktopServices.openUrl(url)
        elif url.path():      # LICENSE, NOTICE… : fichiers du dépôt
            QDesktopServices.openUrl(QUrl(f"{PROJECT_URL}/blob/main/{url.path()}"))
        else:
            self._scroll_to(url.fragment(QUrl.FullyDecoded))

    def _scroll_to(self, anchor: str) -> None:
        """Qt ne crée pas d'ancres pour les titres Markdown : retrouver le titre comme GitHub."""
        block = self.browser.document().begin()
        while block.isValid():
            slug = re.sub(r"[^\w\- ]", "", block.text().lower()).replace(" ", "-")
            if block.blockFormat().headingLevel() and slug == anchor:
                top = self.browser.document().documentLayout().blockBoundingRect(block).top()
                self.browser.verticalScrollBar().setValue(int(top))
                return
            block = block.next()


class DonationWidget(QWidget):
    """Écran Donation (ActiveExercise = 0), affiché au démarrage tant que Donation_Done est faux
    (voir Docs/FD.md et pictures/GUI0.jpg)."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(20)
        picture = QLabel()
        picture.setAlignment(Qt.AlignCenter)
        picture.setPixmap(QPixmap(str(DONATION_PICTURE)).scaledToHeight(420, Qt.SmoothTransformation))
        outer.addWidget(picture)

        # Field_Txt0
        frame = QFrame()
        frame.setObjectName("tipsBox")
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(28, 16, 28, 16)
        lay.setSpacing(14)
        self.title = make_label(26)
        self.title.setAlignment(Qt.AlignCenter)
        lay.addWidget(self.title)
        self.text = make_label(12)
        lay.addWidget(self.text)
        self.btn_donate = QPushButton()
        self.btn_donate.setObjectName("donateBtn")
        self.btn_donate.setCursor(Qt.PointingHandCursor)
        self.btn_donate.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(DONATION_URL)))
        lay.addWidget(self.btn_donate, 0, Qt.AlignLeft)
        outer.addWidget(frame)
        outer.addStretch(1)

    def retranslate(self) -> None:
        self.title.setText(f"<b>{tr('donation_title')}</b>")
        self.text.setText(tr("donation"))
        self.btn_donate.setText(tr("donation_donate"))


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.settings = Settings.load()
        self.settings.language = i18n.set_language(self.settings.language)
        if not self.settings.donation_done and donation_file_found():
            self.settings.donation_done = True
            self.settings.save()
        self.file = PhraseFile()
        self.top = 0                                   # index de la phrase affichée dans Phrase1
        self.results: dict[int, PhraseResult] = {}     # mémoire des résultats par phrase
        self.recorder = audio.Recorder()
        self.stt = SpeechToText(self.settings.model_size, self.settings.language)
        self.worker = Worker()
        self.worker.model_loaded.connect(self._on_model_loaded)
        self.worker.transcribed.connect(self._on_transcribed)
        self.busy = False          # enregistrement ou analyse en cours
        self.record_index = 0
        self.status_text = ""
        self.mic_info = ""
        self.key_recording = False  # enregistrement démarré avec la touche ←
        self.guide = GuideDialog("guide/GUIDE", "guide_title", "err_guide", self)
        self.manual = GuideDialog("README", "manual_title", "err_manual", self)

        self.setWindowTitle("ParkinsonAide")
        self.setStyleSheet(STYLE)
        self.resize(980, 1040)
        self.setFocusPolicy(Qt.StrongFocus)
        self._build_ui()
        self._build_menus()
        self._retranslate()
        # Au démarrage : si le XVF3800 est branché, AGC coupé et gain du micro = Audio_Gain.
        self.xvf_version, self.xvf_configured = xvf3800.configure(self.settings.audio_gain)
        self._select_microphone(self.settings.input_device, initial=True)
        self._load_initial_file()
        self._load_model_async()

    # ------------------------------------------------------------------ interface
    def _build_ui(self) -> None:
        central = QWidget()
        central.setObjectName("central")
        self.setCentralWidget(central)
        outer = QVBoxLayout(central)
        outer.setContentsMargins(40, 16, 40, 20)
        outer.setSpacing(14)

        # Radio_Button_Exercise : choix entre l'exercice 1 et l'exercice 2.
        selector = QHBoxLayout()
        selector.setSpacing(20)
        self.exercise_group = QButtonGroup(self)
        self.exercise_buttons: dict[int, QPushButton] = {}
        for ex in (1, 2):
            b = QPushButton()
            b.setObjectName("exBtn")
            b.setCheckable(True)
            b.setCursor(Qt.PointingHandCursor)
            b.setFocusPolicy(Qt.NoFocus)
            self.exercise_group.addButton(b, ex)
            self.exercise_buttons[ex] = b
            selector.addWidget(b)
        selector.addStretch(1)
        outer.addLayout(selector)

        self.pages = QStackedWidget()
        outer.addWidget(self.pages, 1)
        self.exercise1 = Exercise1Widget(ICONS, device=lambda: self.recorder.device)
        self.exercise1.threshold = self.settings.audio_threshold
        self.exercise1.set_level_range(self.settings.audio_min, self.settings.audio_max)
        self.pages.addWidget(self.exercise1)
        page2 = QWidget()
        self.pages.addWidget(page2)
        root = QVBoxLayout(page2)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(14)

        self.phrase_labels: list[QLabel] = []
        for i in range(NB_FIELDS):
            frame, lay = make_box()
            lab = make_label(20 if i == 0 else 17)
            if i == 0:
                f = lab.font()
                f.setBold(True)
                lab.setFont(f)
            lay.addWidget(lab)
            self.phrase_labels.append(lab)
            root.addWidget(frame)
            if i == 0:
                root.addWidget(self._build_speech_box())

        bottom = QHBoxLayout()
        tips_frame, tips_lay = make_box("tipsBox")
        self.tips_label = make_label(12)
        tips_lay.addWidget(self.tips_label)
        bottom.addWidget(tips_frame, 3)

        score_frame, score_lay = make_box("scoreBox")
        score_frame.setFixedWidth(300)
        score_frame.setMinimumHeight(100)
        self.total_label = make_label(16)
        self.total_label.setAlignment(Qt.AlignCenter)
        score_lay.addWidget(self.total_label)
        right = QVBoxLayout()
        right.addWidget(score_frame)
        right.addStretch(1)
        bottom.addLayout(right, 1)
        root.addLayout(bottom)

        self.statusBar().setStyleSheet("background: #8f8f8f; color: white;")
        self.exercise_group.idClicked.connect(self._on_exercise_clicked)
        self.donation = DonationWidget()
        self.pages.addWidget(self.donation)
        if self.settings.donation_done:
            self._show_exercise(1)
        else:
            # ActiveExercise = 0 : aucun exercice choisi.
            self.pages.setCurrentWidget(self.donation)

    def _exercise(self) -> int:
        """ActiveExercise : 0 = écran Donation, 1 ou 2 = exercice affiché."""
        page = self.pages.currentWidget()
        if page is self.donation:
            return 0
        return 1 if page is self.exercise1 else 2

    def _on_exercise_clicked(self, ex: int) -> None:
        if self.busy and ex != 2:
            # Enregistrement ou analyse en cours dans l'exercice 2 : on y reste.
            self.exercise_buttons[2].setChecked(True)
            self._set_status(tr("wait_busy"))
            return
        self._show_exercise(ex)

    def _show_exercise(self, ex: int) -> None:
        ex = 1 if ex == 1 else 2
        if ex != 1:
            self.exercise1.stop()
        self.exercise_buttons[ex].setChecked(True)
        self.pages.setCurrentIndex(ex - 1)
        self.setFocus()   # les touches fléchées de l'exercice 2 vont à la fenêtre

    def _icon_button(self, icon: str, name: str = "iconBtn", flip: bool = False) -> QPushButton:
        b = QPushButton()
        b.setObjectName(name)
        if flip:
            # Icône retournée verticalement (la flèche « haut » est la flèche « bas » inversée).
            b.setIcon(QIcon(QPixmap.fromImage(QImage(str(ICONS / icon)).mirrored(False, True))))
        else:
            b.setIcon(QIcon(str(ICONS / icon)))
        b.setIconSize(QSize(58, 58))
        b.setFixedSize(68, 68)
        b.setCursor(Qt.PointingHandCursor)
        b.setFocusPolicy(Qt.NoFocus)
        return b

    def _build_speech_box(self) -> QFrame:
        frame, lay = make_box()
        frame.setMinimumHeight(100)
        self.speech_label = make_label(17)
        lay.addWidget(self.speech_label, 1)

        self.btn_record = self._icon_button("record.png", "recordBtn")
        self.btn_play = self._icon_button("play-button.png")
        self.btn_down = self._icon_button("down-arrow.png")
        self.btn_up = self._icon_button("down-arrow.png", flip=True)

        # À droite : Field_Level + Slider_Audio au-dessus des boutons, la barre aussi large que les boutons
        right = QGridLayout()
        right.setHorizontalSpacing(12)
        right.setVerticalSpacing(6)
        level_col = QVBoxLayout()
        level_col.setSpacing(0)
        self.level_caption = make_label(10)
        self.level_caption.setStyleSheet("font-weight: bold;")
        self.level_label = make_label(17)
        self.level_label.setStyleSheet("font-weight: bold;")
        self.level_label.setMinimumWidth(self.level_label.fontMetrics().horizontalAdvance("0.000") + 12)
        for lab in (self.level_caption, self.level_label):
            lab.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            level_col.addWidget(lab)
        right.addLayout(level_col, 0, 0)
        self.slider_audio = AudioBar(self.settings.audio_threshold, border=3)
        self.slider_audio.set_range(self.settings.audio_min, self.settings.audio_max)
        self.slider_audio.setFixedHeight(34)
        right.addWidget(self.slider_audio, 0, 1, Qt.AlignVCenter)
        buttons = QHBoxLayout()
        for b in (self.btn_record, self.btn_play, self.btn_down, self.btn_up):
            buttons.addWidget(b, 0, Qt.AlignVCenter)
        right.addLayout(buttons, 1, 1)
        lay.addLayout(right)

        self.level_timer = QTimer(self)
        self.level_timer.setInterval(LEVEL_MS)
        self.level_timer.timeout.connect(self._update_level)
        self._update_level()

        self.btn_record.pressed.connect(self._on_record_pressed)
        self.btn_record.released.connect(self._on_record_released)
        self.btn_play.clicked.connect(self._on_play)
        # « clicked » est émis au relâchement du bouton, comme demandé.
        self.btn_down.clicked.connect(lambda: self._shift(-1))
        self.btn_up.clicked.connect(lambda: self._shift(+1))
        return frame

    def _build_menus(self) -> None:
        self.menuBar().clear()
        for menu in self.menuBar().findChildren(QMenu, options=Qt.FindDirectChildrenOnly):
            menu.deleteLater()
        m_file = self.menuBar().addMenu(tr("menu_file"))
        entries = [
            ("act_new", self._file_new, QKeySequence.New),
            ("act_open", self._file_open, QKeySequence.Open),
            ("act_save", self._file_save, QKeySequence.Save),
            ("act_save_as", self._file_save_as, QKeySequence.SaveAs),
            (None, None, None),
            ("act_edit", self._file_edit, QKeySequence("Ctrl+M")),
            (None, None, None),
            ("act_quit", self.close, QKeySequence.Quit),
        ]
        if not self.settings.donation_done:
            # Sans don : ni Nouveau, ni Enregistrer (sous), ni Modifier (raccourcis compris).
            entries = [entries[1], entries[-2], entries[-1]]
        for key_text, slot, key in entries:
            if key_text is None:
                m_file.addSeparator()
                continue
            act = QAction(tr(key_text), self)
            act.setShortcut(key)
            act.triggered.connect(slot)
            m_file.addAction(act)

        m_settings = self.menuBar().addMenu(tr("menu_settings"))
        self.mic_menu = m_settings.addMenu(tr("menu_mic"))
        self.mic_menu.aboutToShow.connect(self._fill_mic_menu)

        model_menu = m_settings.addMenu(tr("menu_model"))
        group = QActionGroup(model_menu)
        for size in MODEL_SIZES:
            act = QAction(tr(f"model_{size}"), model_menu, checkable=True)
            act.setChecked(size == self.settings.model_size)
            act.triggered.connect(lambda _=False, s=size: self._change_model(s))
            group.addAction(act)
            model_menu.addAction(act)

        audio_settings = QAction(tr("menu_audio"), self)
        audio_settings.triggered.connect(self._change_audio)
        m_settings.addAction(audio_settings)

        lang_menu = self.menuBar().addMenu(tr("menu_language"))
        group = QActionGroup(lang_menu)
        for code, name in i18n.LANGUAGES:
            act = QAction(name, lang_menu, checkable=True)
            act.setChecked(code == self.settings.language)
            # Différé : le menu est reconstruit, il ne doit pas être détruit pendant son propre signal.
            act.triggered.connect(
                lambda _=False, c=code: QTimer.singleShot(0, lambda: self._change_language(c)))
            group.addAction(act)
            lang_menu.addAction(act)

        m_help = self.menuBar().addMenu(tr("menu_help"))
        guide = QAction(tr("act_guide"), self)
        guide.triggered.connect(lambda: self._show_document(self.guide))
        m_help.addAction(guide)
        manual = QAction(tr("act_manual"), self)
        manual.triggered.connect(lambda: self._show_document(self.manual))
        m_help.addAction(manual)
        about = QAction(tr("act_about"), self)
        about.triggered.connect(self._about)
        m_help.addAction(about)

    def _change_audio(self) -> None:
        """Réglages → Audio : seuil, plage de Slider_Audio et gain du XVF3800 (enregistrés)."""
        dlg = AudioDialog(self.settings, self)
        if dlg.exec() != QDialog.Accepted:
            return
        st = self.settings
        gain_changed = dlg.gain.value() != st.audio_gain
        st.audio_threshold = dlg.threshold.value()
        st.audio_min = dlg.minimum.value()
        st.audio_max = dlg.maximum.value()
        st.audio_gain = dlg.gain.value()
        st.save()
        for bar in (self.exercise1, self.slider_audio):
            bar.threshold = st.audio_threshold
        self.exercise1.set_level_range(st.audio_min, st.audio_max)
        self.slider_audio.set_range(st.audio_min, st.audio_max)
        self._update_level()
        if gain_changed:
            self.xvf_version, self.xvf_configured = xvf3800.configure(st.audio_gain)
            self._update_mic_info()

    def _update_level(self) -> None:
        """Exercice 2 : Field_Level et Slider_Audio = Audio_Level pendant l'enregistrement."""
        level = self.recorder.level
        self.level_label.setText("-" if level is None else f"{level:.3f}")
        self.slider_audio.show_level(level)
        if level is None:
            self.level_timer.stop()

    def _retranslate(self) -> None:
        """Textes fixes de la fenêtre dans la langue courante."""
        self.btn_record.setToolTip(tr("tip_record"))
        self.btn_play.setToolTip(tr("tip_play"))
        self.btn_down.setToolTip(tr("tip_down"))
        self.btn_up.setToolTip(tr("tip_up"))
        self.tips_label.setText(tr("tips"))
        self.level_caption.setText(tr("ex1_level"))
        for ex, b in self.exercise_buttons.items():
            b.setText(tr("exercise", n=ex))
        self.exercise1.retranslate()
        self.donation.retranslate()
        for dlg in (self.guide, self.manual):
            if dlg.isVisible():
                self._show_document(dlg)

    # ------------------------------------------------------------------ clavier
    def _key_button(self, key: int) -> QPushButton | None:
        return {KEY_RECORD: self.btn_record, KEY_PLAY: self.btn_play,
                KEY_DOWN: self.btn_down, KEY_UP: self.btn_up}.get(key)

    def keyPressEvent(self, event) -> None:  # noqa: N802
        btn = self._key_button(event.key()) if self._exercise() == 2 else None
        mods = Qt.ShiftModifier | Qt.ControlModifier | Qt.AltModifier | Qt.MetaModifier
        if btn is None or event.modifiers() & mods:
            super().keyPressEvent(event)
            return
        event.accept()
        if event.isAutoRepeat() or not btn.isEnabled():
            return
        btn.setDown(True)   # même aspect qu'un clic de souris
        if btn is self.btn_record:
            self._on_record_pressed()
            self.key_recording = self.recorder.recording
            if not self.key_recording:
                btn.setDown(False)

    def keyReleaseEvent(self, event) -> None:  # noqa: N802
        btn = self._key_button(event.key()) if self._exercise() == 2 else None
        if btn is None:
            super().keyReleaseEvent(event)
            return
        event.accept()
        if event.isAutoRepeat() or not btn.isDown():
            return
        btn.setDown(False)
        # Comme pour la souris, l'action a lieu au relâchement de la touche.
        if btn is self.btn_record:
            self._release_record_key()
        elif btn is self.btn_play:
            self._on_play()
        elif btn is self.btn_down:
            self._shift(-1)
        elif btn is self.btn_up:
            self._shift(+1)

    def _release_record_key(self) -> None:
        if self.key_recording:
            self.key_recording = False
            self.btn_record.setDown(False)
            self._on_record_released()

    def changeEvent(self, event) -> None:  # noqa: N802
        # Si la fenêtre perd le focus pendant que ← est maintenue, le relâchement n'arrivera
        # jamais : on arrête l'enregistrement comme si la touche avait été relâchée.
        if event.type() == QEvent.ActivationChange and not self.isActiveWindow():
            self._release_record_key()
            for b in (self.btn_play, self.btn_down, self.btn_up):
                b.setDown(False)
        super().changeEvent(event)

    # ------------------------------------------------------------------ langue
    def _example_file(self, lang: str) -> Path:
        name = i18n.EXAMPLE_FILES[lang]
        example = phrases_dir() / name
        bundled = ROOT / "phrases" / name
        if not example.is_file() and bundled.is_file():
            shutil.copyfile(bundled, example)
        if not example.is_file():
            example = app_dir() / name
            example.write_text("\n".join(DEFAULT_PHRASES[lang]) + "\n", encoding="utf-8")
        return example

    def _change_language(self, lang: str) -> None:
        old = self.settings.language
        if lang == old:
            return
        self.settings.language = i18n.set_language(lang)
        self.settings.save()
        self.stt.language = self.settings.language
        self._build_menus()
        self._retranslate()
        # Au démarrage : si le XVF3800 est branché, AGC coupé et gain du micro = Audio_Gain.
        self.xvf_version, self.xvf_configured = xvf3800.configure(self.settings.audio_gain)
        self._select_microphone(self.settings.input_device, initial=True)
        # Le fichier d'exemple de l'autre langue est remplacé par celui de la nouvelle langue.
        if (self.file.path is not None and not self.file.modified and not self.busy
                and self.file.path.name == i18n.EXAMPLE_FILES[old]):
            self._try_load(self._example_file(self.settings.language), quiet=True)
        else:
            self._refresh()
        self._set_status(tr("language_set"))

    # ------------------------------------------------------------------ fichiers
    def _load_initial_file(self) -> None:
        last = Path(self.settings.last_file) if self.settings.last_file else None
        if last and last.is_file() and self._try_load(last, quiet=True):
            return
        self._try_load(self._example_file(self.settings.language), quiet=False)

    def _try_load(self, path: Path, quiet: bool = False) -> bool:
        try:
            self.file.load(path)
        except OSError as e:
            if not quiet:
                QMessageBox.warning(self, tr("error"), tr("err_open", path=path, err=e))
            return False
        self.settings.last_file = str(path)
        self.settings.save()
        self._reset_view()
        self._set_status(tr("loaded", name=path.name, n=len(self.file)))
        return True

    def _reset_view(self) -> None:
        self.top = 0
        self.results.clear()
        self._refresh()

    def _confirm_discard(self) -> bool:
        if not self.file.modified:
            return True
        r = QMessageBox.question(
            self, tr("unsaved_title"), tr("unsaved_text"),
            QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel, QMessageBox.Save)
        if r == QMessageBox.Save:
            return self._file_save()
        return r == QMessageBox.Discard

    def _file_new(self) -> None:
        if self.busy or not self._confirm_discard():
            return
        dlg = EditPhrasesDialog([], self)
        dlg.setWindowTitle(tr("edit_new_title"))
        if dlg.exec() != QDialog.Accepted:
            return
        self.file.new()
        self.file.set_phrases(dlg.phrases())
        self._reset_view()
        if not self._file_save_as():
            self._set_status(tr("new_unsaved"))

    def _file_open(self) -> None:
        if self.busy or not self._confirm_discard():
            return
        start = str(self.file.path.parent) if self.file.path else str(phrases_dir())
        path, _ = QFileDialog.getOpenFileName(self, tr("open_title"), start, tr("txt_filter"))
        if path:
            self._try_load(Path(path))

    def _file_save(self) -> bool:
        if self.file.path is None:
            return self._file_save_as()
        try:
            self.file.save()
        except OSError as e:
            QMessageBox.warning(self, tr("error"), tr("err_save", err=e))
            return False
        self.settings.last_file = str(self.file.path)
        self.settings.save()
        self._update_title()
        self._set_status(tr("saved", name=self.file.path.name))
        return True

    def _file_save_as(self) -> bool:
        start = str(self.file.path) if self.file.path else str(phrases_dir() / tr("new_file_name"))
        path, _ = QFileDialog.getSaveFileName(self, tr("save_title"), start, tr("txt_filter"))
        if not path:
            return False
        if not Path(path).suffix:
            path += ".txt"
        self.file.path = Path(path)
        return self._file_save()

    def _file_edit(self) -> None:
        if self.busy:
            return
        dlg = EditPhrasesDialog(self.file.phrases, self)
        if dlg.exec() != QDialog.Accepted:
            return
        before = list(self.file.phrases)
        self.file.set_phrases(dlg.phrases())
        if self.file.phrases != before:
            # Les phrases ont changé : les résultats mémorisés ne correspondent plus.
            self.results.clear()
            self.top = min(self.top, max(0, len(self.file) - 1))
            self._refresh()
            self._set_status(tr("edited"))

    def closeEvent(self, event) -> None:  # noqa: N802
        if self.recorder.recording:
            self.recorder.stop()
        if self._confirm_discard():
            self.settings.save()
            event.accept()
        else:
            event.ignore()

    # ------------------------------------------------------------------ affichage
    def _update_title(self) -> None:
        name = self.file.path.name if self.file.path else tr("untitled")
        self.setWindowTitle(f"ParkinsonAide — {name}{' *' if self.file.modified else ''}")

    def _refresh(self) -> None:
        self._update_title()
        n = len(self.file)
        current = self.results.get(self.top)
        for i, lab in enumerate(self.phrase_labels):
            idx = self.top + i
            text = self.file.get(idx)
            if i == 0 and current is not None:
                lab.setText(self._colored(text, current.result.reference_matched, missed_only=True))
            else:
                lab.setText(html.escape(text))
            lab.setToolTip(tr("phrase_pos", i=idx + 1, n=n) if text else "")

        if n == 0:
            self.speech_label.setText(f"<i>{html.escape(tr('empty_file'))}</i>")
        elif not self.busy:
            self._show_speech_result()

        self.btn_down.setEnabled(not self.busy and self.top > 0)
        self.btn_up.setEnabled(not self.busy and self.top < n - 1)
        self.btn_record.setEnabled(n > 0 and not (self.busy and not self.recorder.recording))
        self.btn_play.setEnabled(not self.recorder.recording and LAST_RECORDING.is_file())
        self._update_total()

    def _show_speech_result(self) -> None:
        res = self.results.get(self.top)
        pos = (f"<span style='color:#777; font-size:11pt'>"
               f"{tr('phrase_pos', i=self.top + 1, n=len(self.file))}</span>")
        if res is None:
            self.speech_label.setText(
                f"{pos}<br><span style='color:#888'>{html.escape(tr('instructions'))}</span>")
            return
        recog = (self._colored(res.text, res.result.hypothesis_matched) if res.text
                 else f"<i style='color:#888'>{html.escape(tr('no_speech'))}</i>")
        s = res.result.score
        color = COLOR_OK if s >= 80 else COLOR_PARTIAL if s >= 50 else COLOR_MISS
        self.speech_label.setText(
            f"{pos}<br>{recog}<br><b style='color:{color}; font-size:19pt'>{tr('score', s=s)}</b>")

    @staticmethod
    def _colored(text: str, matched: list[bool], missed_only: bool = False) -> str:
        parts = []
        for token, frac in token_status(text, matched):
            t = html.escape(token)
            if frac < 0 or (missed_only and frac == 1):
                parts.append(t)
            elif frac == 1:
                parts.append(f"<span style='color:{COLOR_OK}'>{t}</span>")
            elif frac > 0:
                parts.append(f"<span style='color:{COLOR_PARTIAL}'>{t}</span>")
            else:
                style = f"color:{COLOR_MISS}" + ("; text-decoration:underline" if missed_only else "")
                parts.append(f"<span style='{style}'>{t}</span>")
        return " ".join(parts)

    def _update_total(self) -> None:
        if not self.results:
            self.total_label.setText(f"<b>{tr('total')}</b><br><span style='color:#888'>—</span>")
            return
        scores = [r.result.score for r in self.results.values()]
        avg = round(sum(scores) / len(scores))
        color = COLOR_OK if avg >= 80 else COLOR_PARTIAL if avg >= 50 else COLOR_MISS
        self.total_label.setText(
            f"<b>{tr('total')}</b><br><span style='font-size:26pt; color:{color}'><b>{avg} %</b></span>"
            f"<br><span style='font-size:11pt; color:#666'>{tr('total_count', n=len(scores))}</span>")

    def _set_status(self, text: str) -> None:
        self.status_text = text
        self.statusBar().showMessage(text)

    # ------------------------------------------------------------------ navigation
    def _shift(self, step: int) -> None:
        if self.busy:
            return
        new_top = self.top + step
        if 0 <= new_top < len(self.file):
            self.top = new_top
            self._refresh()

    # ------------------------------------------------------------------ enregistrement
    def _on_record_pressed(self) -> None:
        if self.busy or len(self.file) == 0:
            return
        audio.sd.stop()  # arrêter une éventuelle lecture
        try:
            self.recorder.start()
        except Exception as e:
            QMessageBox.warning(self, tr("mic_title"), tr("err_record", err=e))
            return
        self.busy = True
        self.record_index = self.top
        self.btn_record.setProperty("recording", True)
        self.btn_record.style().polish(self.btn_record)
        self.level_timer.start()
        self.speech_label.setText(f"<b style='color:{COLOR_MISS}'>{html.escape(tr('recording'))}</b><br>"
                                  f"{html.escape(tr('recording_hint'))}")
        self._refresh()

    def _on_record_released(self) -> None:
        if not self.recorder.recording:
            return
        self.btn_record.setEnabled(False)
        QTimer.singleShot(STOP_DELAY_MS, self._stop_recording)

    def _stop_recording(self) -> None:
        samples = self.recorder.stop()
        self.btn_record.setProperty("recording", False)
        self.btn_record.style().polish(self.btn_record)
        try:
            audio.save_wav(LAST_RECORDING, samples)
        except Exception as e:
            self._set_status(tr("err_wav", err=e))
        wait = "" if self.stt.ready else tr("analysing_wait")
        self.speech_label.setText(f"<i>{html.escape(tr('analysing', wait=wait))}</i>")
        self._refresh()
        index = self.record_index
        stt = self.stt

        def job() -> None:
            try:
                text = stt.transcribe(samples)
                self.worker.transcribed.emit(index, text, "")
            except Exception as e:  # noqa: BLE001
                self.worker.transcribed.emit(index, "", str(e))

        threading.Thread(target=job, daemon=True).start()

    def _on_transcribed(self, index: int, text: str, error: str) -> None:
        self.busy = False
        if error:
            QMessageBox.warning(self, tr("stt_title"), tr("err_stt", err=error))
        else:
            reference = self.file.get(index)
            self.results[index] = PhraseResult(text, score_words(reference, text))
        self._refresh()

    def _on_play(self) -> None:
        if not LAST_RECORDING.is_file():
            return
        try:
            audio.play_wav(LAST_RECORDING)
        except Exception as e:
            QMessageBox.warning(self, tr("play_title"), tr("err_play", err=e))

    # ------------------------------------------------------------------ micro / modèle
    def _fill_mic_menu(self) -> None:
        self.mic_menu.clear()
        group = QActionGroup(self.mic_menu)
        auto = QAction(tr("mic_auto"), self.mic_menu, checkable=True)
        auto.setChecked(not self.settings.input_device)
        auto.triggered.connect(lambda: self._select_microphone(""))
        group.addAction(auto)
        self.mic_menu.addAction(auto)
        self.mic_menu.addSeparator()
        try:
            devices = audio.list_input_devices()
        except Exception:
            devices = []
        for _, name in devices:
            act = QAction(name, self.mic_menu, checkable=True)
            act.setChecked(name == self.settings.input_device)
            act.triggered.connect(lambda _=False, n=name: self._select_microphone(n))
            group.addAction(act)
            self.mic_menu.addAction(act)

    def _select_microphone(self, name: str, initial: bool = False) -> None:
        self.settings.input_device = name
        if not initial:
            self.settings.save()
            # Le XVF3800 a pu être branché depuis le démarrage : on le cherche et on le règle à nouveau.
            self.xvf_version, self.xvf_configured = xvf3800.configure(self.settings.audio_gain)
        try:
            self.recorder.device = audio.find_input_device(name)
            dev_name = (audio.sd.query_devices(self.recorder.device)["name"]
                        if self.recorder.device is not None else tr("default_device"))
        except Exception as e:  # noqa: BLE001
            self.recorder.device = None
            dev_name = tr("unavailable", err=e)
        self.dev_name = dev_name
        self._update_mic_info()

    def _update_mic_info(self) -> None:
        if self.xvf_version is None:
            xvf = tr("xvf_missing")
        else:
            xvf = tr("xvf_found", v=self.xvf_version)
            if not self.xvf_configured:
                xvf += tr("xvf_config_failed")
        self.mic_info = tr("mic_info", name=self.dev_name, xvf=xvf)
        self._set_status(self.mic_info)

    def _load_model_async(self) -> None:
        self._set_status(tr("model_loading", size=self.stt.model_size))
        stt = self.stt

        def job() -> None:
            try:
                stt.load()
                self.worker.model_loaded.emit("")
            except Exception as e:  # noqa: BLE001
                self.worker.model_loaded.emit(str(e))

        threading.Thread(target=job, daemon=True).start()

    def _on_model_loaded(self, error: str) -> None:
        if error:
            self._set_status(tr("model_failed"))
            QMessageBox.warning(self, tr("stt_title"),
                                tr("err_model", size=self.stt.model_size, err=error))
        else:
            self._set_status(tr("ready", info=self.mic_info))

    def _change_model(self, size: str) -> None:
        if size == self.settings.model_size:
            return
        if self.busy:
            QMessageBox.information(self, tr("model_title"), tr("wait_busy"))
            QTimer.singleShot(0, self._build_menus)   # remet la coche sur le modèle actuel
            return
        self.settings.model_size = size
        self.settings.save()
        self.stt = SpeechToText(size, self.settings.language)
        self._load_model_async()

    def _show_document(self, dlg: GuideDialog) -> None:
        try:
            dlg.load(self.settings.language)
        except OSError as e:
            QMessageBox.warning(self, tr(dlg.title_key), tr(dlg.error_key, err=e))
            return
        dlg.show()
        dlg.raise_()
        dlg.activateWindow()

    def _about(self) -> None:
        AboutDialog(self).exec()
