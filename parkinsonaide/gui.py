"""Fenêtre principale de ParkinsonAide."""

from __future__ import annotations

import html
import shutil
import sys
import threading
from dataclasses import dataclass
from pathlib import Path

from PySide6.QtCore import QObject, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QAction, QActionGroup, QFont, QIcon, QKeySequence
from PySide6.QtWidgets import (
    QDialog, QDialogButtonBox, QFileDialog, QFrame, QHBoxLayout, QLabel, QMainWindow,
    QMessageBox, QPlainTextEdit, QPushButton, QSizePolicy, QVBoxLayout, QWidget,
)

from . import audio, xvf3800
from .phrases import DEFAULT_PHRASES, PhraseFile
from .scoring import ScoreResult, score_words, token_status
from .settings import Settings, app_dir
from .stt import SpeechToText

ROOT = Path(__file__).resolve().parent.parent
ICONS = ROOT / "icons"
FROZEN = getattr(sys, "frozen", False)


def phrases_dir() -> Path:
    """Dossier des fichiers de phrases : le projet en développement, Documents une fois installé
    (le dossier d'installation n'est pas forcément modifiable)."""
    if not FROZEN:
        return ROOT / "phrases"
    d = Path.home() / "Documents" / "ParkinsonAide"
    d.mkdir(parents=True, exist_ok=True)
    return d
LAST_RECORDING = app_dir() / "derniere_prise.wav"
STOP_DELAY_MS = 500
NB_FIELDS = 6
MODEL_SIZES = [("tiny", "Très rapide (tiny)"), ("base", "Rapide (base)"),
               ("small", "Équilibré (small)"), ("medium", "Précis (medium)"),
               ("large-v3", "Très précis (large-v3)")]

COLOR_OK = "#1b8a3a"
COLOR_PARTIAL = "#d07a00"
COLOR_MISS = "#c62828"

STYLE = """
QMainWindow, #central { background: #a6a6a6; }
QFrame#box { background: white; border: 4px solid #5b2a86; border-radius: 14px; }
QFrame#scoreBox { background: white; border: 6px solid #1f9e3a; border-radius: 14px; }
QFrame#box QLabel, QFrame#scoreBox QLabel { color: #111; background: transparent; border: none; }
QLabel#tips { color: white; font-weight: bold; }
QPushButton#iconBtn { border: none; background: transparent; border-radius: 10px; padding: 2px; }
QPushButton#iconBtn:hover { background: #eee6f5; }
QPushButton#iconBtn:pressed { background: #d9c8ea; }
QPushButton#iconBtn:disabled { background: transparent; }
QPushButton#recordBtn { border: none; background: transparent; border-radius: 10px; padding: 2px; }
QPushButton#recordBtn[recording="true"] { background: #ffd0d0; }
"""

TIPS = (
    "<b style='font-size:15pt'>Conseils pour l'exercice</b><br><br>"
    "• Inspirez bien avant chaque phrase.<br>"
    "• Parlez plus fort que d'habitude : ce qui vous semble « trop fort » "
    "est souvent juste le bon volume.<br>"
    "• Faites-le tous les jours, 10 à 15 minutes, debout ou bien assis droit.<br>"
    "• Un orthophoniste peut proposer un programme adapté (par exemple la méthode "
    "LSVT LOUD, conçue pour la maladie de Parkinson)."
)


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
        self.setWindowTitle("Modifier les phrases")
        self.resize(760, 560)
        lay = QVBoxLayout(self)
        lay.addWidget(QLabel("Une phrase par ligne. Les lignes vides sont ignorées."))
        self.editor = QPlainTextEdit("\n".join(phrases))
        f = self.editor.font()
        f.setPointSize(13)
        self.editor.setFont(f)
        lay.addWidget(self.editor)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Ok).setText("Valider")
        buttons.button(QDialogButtonBox.Cancel).setText("Annuler")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        lay.addWidget(buttons)

    def phrases(self) -> list[str]:
        return self.editor.toPlainText().splitlines()


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.settings = Settings.load()
        self.file = PhraseFile()
        self.top = 0                                   # index de la phrase affichée dans Phrase1
        self.results: dict[int, PhraseResult] = {}     # mémoire des résultats par phrase
        self.recorder = audio.Recorder()
        self.stt = SpeechToText(self.settings.model_size)
        self.worker = Worker()
        self.worker.model_loaded.connect(self._on_model_loaded)
        self.worker.transcribed.connect(self._on_transcribed)
        self.busy = False          # enregistrement ou analyse en cours
        self.record_index = 0
        self.status_text = ""

        self.setWindowTitle("ParkinsonAide")
        self.setStyleSheet(STYLE)
        self.resize(980, 1040)
        self._build_ui()
        self._build_menus()
        self._select_microphone(self.settings.input_device, initial=True)
        self._load_initial_file()
        self._load_model_async()

    # ------------------------------------------------------------------ interface
    def _build_ui(self) -> None:
        central = QWidget()
        central.setObjectName("central")
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(40, 30, 40, 20)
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
        tips = QLabel(TIPS)
        tips.setObjectName("tips")
        tips.setWordWrap(True)
        tips.setTextFormat(Qt.RichText)
        f = tips.font()
        f.setPointSize(13)
        tips.setFont(f)
        bottom.addWidget(tips, 3)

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

    def _icon_button(self, icon: str, tip: str, name: str = "iconBtn") -> QPushButton:
        b = QPushButton()
        b.setObjectName(name)
        b.setIcon(QIcon(str(ICONS / icon)))
        b.setIconSize(QSize(58, 58))
        b.setFixedSize(68, 68)
        b.setToolTip(tip)
        b.setCursor(Qt.PointingHandCursor)
        b.setFocusPolicy(Qt.NoFocus)
        return b

    def _build_speech_box(self) -> QFrame:
        frame, lay = make_box()
        frame.setMinimumHeight(100)
        self.speech_label = make_label(17)
        lay.addWidget(self.speech_label, 1)

        self.btn_record = self._icon_button(
            "record.png", "Maintenir appuyé pendant la lecture de la phrase", "recordBtn")
        self.btn_play = self._icon_button("play-button.png", "Écouter le dernier enregistrement")
        self.btn_down = self._icon_button("down-arrow.png", "Phrase précédente")
        self.btn_up = self._icon_button("up-arrow.png", "Phrase suivante")
        for b in (self.btn_record, self.btn_play, self.btn_down, self.btn_up):
            lay.addWidget(b, 0, Qt.AlignVCenter)

        self.btn_record.pressed.connect(self._on_record_pressed)
        self.btn_record.released.connect(self._on_record_released)
        self.btn_play.clicked.connect(self._on_play)
        # « clicked » est émis au relâchement du bouton, comme demandé.
        self.btn_down.clicked.connect(lambda: self._shift(-1))
        self.btn_up.clicked.connect(lambda: self._shift(+1))
        return frame

    def _build_menus(self) -> None:
        m_file = self.menuBar().addMenu("&Fichier")
        for text, slot, key in (
            ("&Nouveau…", self._file_new, QKeySequence.New),
            ("&Ouvrir…", self._file_open, QKeySequence.Open),
            ("&Enregistrer", self._file_save, QKeySequence.Save),
            ("Enregistrer &sous…", self._file_save_as, QKeySequence.SaveAs),
            (None, None, None),
            ("&Modifier les phrases…", self._file_edit, QKeySequence("Ctrl+M")),
            (None, None, None),
            ("&Quitter", self.close, QKeySequence.Quit),
        ):
            if text is None:
                m_file.addSeparator()
                continue
            act = QAction(text, self)
            act.setShortcut(key)
            act.triggered.connect(slot)
            m_file.addAction(act)

        m_settings = self.menuBar().addMenu("&Réglages")
        self.mic_menu = m_settings.addMenu("&Microphone")
        self.mic_menu.aboutToShow.connect(self._fill_mic_menu)

        model_menu = m_settings.addMenu("Modèle de &reconnaissance vocale")
        group = QActionGroup(self)
        for size, label in MODEL_SIZES:
            act = QAction(label, self, checkable=True)
            act.setChecked(size == self.settings.model_size)
            act.triggered.connect(lambda _=False, s=size: self._change_model(s))
            group.addAction(act)
            model_menu.addAction(act)

        m_help = self.menuBar().addMenu("&Aide")
        about = QAction("À &propos", self)
        about.triggered.connect(self._about)
        m_help.addAction(about)

    # ------------------------------------------------------------------ fichiers
    def _load_initial_file(self) -> None:
        last = Path(self.settings.last_file) if self.settings.last_file else None
        if last and last.is_file() and self._try_load(last, quiet=True):
            return
        example = phrases_dir() / "phrases_exemple.txt"
        bundled = ROOT / "phrases" / "phrases_exemple.txt"
        if not example.is_file() and bundled.is_file():
            shutil.copyfile(bundled, example)
        if not example.is_file():
            example = app_dir() / "phrases_exemple.txt"
            example.write_text("\n".join(DEFAULT_PHRASES) + "\n", encoding="utf-8")
        self._try_load(example, quiet=False)

    def _try_load(self, path: Path, quiet: bool = False) -> bool:
        try:
            self.file.load(path)
        except OSError as e:
            if not quiet:
                QMessageBox.warning(self, "Erreur", f"Impossible d'ouvrir le fichier :\n{path}\n\n{e}")
            return False
        self.settings.last_file = str(path)
        self.settings.save()
        self._reset_view()
        self._set_status(f"Fichier chargé : {path.name} ({len(self.file)} phrases)")
        return True

    def _reset_view(self) -> None:
        self.top = 0
        self.results.clear()
        self._refresh()

    def _confirm_discard(self) -> bool:
        if not self.file.modified:
            return True
        r = QMessageBox.question(
            self, "Modifications non enregistrées",
            "Le fichier de phrases a été modifié. Voulez-vous l'enregistrer ?",
            QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel, QMessageBox.Save)
        if r == QMessageBox.Save:
            return self._file_save()
        return r == QMessageBox.Discard

    def _file_new(self) -> None:
        if self.busy or not self._confirm_discard():
            return
        dlg = EditPhrasesDialog([], self)
        dlg.setWindowTitle("Nouveau fichier de phrases")
        if dlg.exec() != QDialog.Accepted:
            return
        self.file.new()
        self.file.set_phrases(dlg.phrases())
        self._reset_view()
        if not self._file_save_as():
            self._set_status("Nouveau fichier non enregistré")

    def _file_open(self) -> None:
        if self.busy or not self._confirm_discard():
            return
        start = str(self.file.path.parent) if self.file.path else str(phrases_dir())
        path, _ = QFileDialog.getOpenFileName(self, "Ouvrir un fichier de phrases", start,
                                              "Fichiers texte (*.txt);;Tous les fichiers (*)")
        if path:
            self._try_load(Path(path))

    def _file_save(self) -> bool:
        if self.file.path is None:
            return self._file_save_as()
        try:
            self.file.save()
        except OSError as e:
            QMessageBox.warning(self, "Erreur", f"Impossible d'enregistrer :\n{e}")
            return False
        self.settings.last_file = str(self.file.path)
        self.settings.save()
        self._update_title()
        self._set_status(f"Fichier enregistré : {self.file.path.name}")
        return True

    def _file_save_as(self) -> bool:
        start = str(self.file.path) if self.file.path else str(phrases_dir() / "nouvelles_phrases.txt")
        path, _ = QFileDialog.getSaveFileName(self, "Enregistrer le fichier de phrases", start,
                                              "Fichiers texte (*.txt);;Tous les fichiers (*)")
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
            self._set_status("Phrases modifiées (pensez à enregistrer)")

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
        name = self.file.path.name if self.file.path else "Sans titre"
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
            lab.setToolTip(f"Phrase {idx + 1} / {n}" if text else "")

        if n == 0:
            self.speech_label.setText("<i>Le fichier ne contient aucune phrase. "
                                      "Utilisez Fichier → Modifier les phrases.</i>")
        elif not self.busy:
            self._show_speech_result()

        self.btn_down.setEnabled(not self.busy and self.top > 0)
        self.btn_up.setEnabled(not self.busy and self.top < n - 1)
        self.btn_record.setEnabled(n > 0 and not (self.busy and not self.recorder.recording))
        self.btn_play.setEnabled(not self.recorder.recording and LAST_RECORDING.is_file())
        self._update_total()

    def _show_speech_result(self) -> None:
        res = self.results.get(self.top)
        pos = f"<span style='color:#777; font-size:11pt'>Phrase {self.top + 1} / {len(self.file)}</span>"
        if res is None:
            self.speech_label.setText(
                f"{pos}<br><span style='color:#888'>Maintenez le bouton rouge appuyé "
                f"et lisez la première phrase à voix haute.</span>")
            return
        recog = (self._colored(res.text, res.result.hypothesis_matched) if res.text
                 else "<i style='color:#888'>(aucune parole reconnue)</i>")
        s = res.result.score
        color = COLOR_OK if s >= 80 else COLOR_PARTIAL if s >= 50 else COLOR_MISS
        self.speech_label.setText(
            f"{pos}<br>{recog}<br><b style='color:{color}; font-size:19pt'>Score : {s} %</b>")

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
            self.total_label.setText("<b>Score total</b><br><span style='color:#888'>—</span>")
            return
        scores = [r.result.score for r in self.results.values()]
        avg = round(sum(scores) / len(scores))
        color = COLOR_OK if avg >= 80 else COLOR_PARTIAL if avg >= 50 else COLOR_MISS
        self.total_label.setText(
            f"<b>Score total</b><br><span style='font-size:26pt; color:{color}'><b>{avg} %</b></span>"
            f"<br><span style='font-size:11pt; color:#666'>{len(scores)} phrase(s) lue(s)</span>")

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
            QMessageBox.warning(self, "Microphone", f"Impossible de démarrer l'enregistrement :\n{e}")
            return
        self.busy = True
        self.record_index = self.top
        self.btn_record.setProperty("recording", True)
        self.btn_record.style().polish(self.btn_record)
        self.speech_label.setText(f"<b style='color:{COLOR_MISS}'>● Enregistrement en cours…</b><br>"
                                  "Lisez la première phrase à voix haute, puis relâchez le bouton.")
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
            self._set_status(f"Impossible d'enregistrer le fichier audio : {e}")
        wait = "" if self.stt.ready else " (chargement du modèle, patientez…)"
        self.speech_label.setText(f"<i>Analyse de la parole en cours{wait}…</i>")
        self._refresh()
        index = self.record_index

        def job() -> None:
            try:
                text = self.stt.transcribe(samples)
                self.worker.transcribed.emit(index, text, "")
            except Exception as e:  # noqa: BLE001
                self.worker.transcribed.emit(index, "", str(e))

        threading.Thread(target=job, daemon=True).start()

    def _on_transcribed(self, index: int, text: str, error: str) -> None:
        self.busy = False
        if error:
            QMessageBox.warning(self, "Reconnaissance vocale", f"Erreur pendant l'analyse :\n{error}")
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
            QMessageBox.warning(self, "Lecture", f"Impossible de lire l'enregistrement :\n{e}")

    # ------------------------------------------------------------------ micro / modèle
    def _fill_mic_menu(self) -> None:
        self.mic_menu.clear()
        group = QActionGroup(self.mic_menu)
        auto = QAction("Automatique (ReSpeaker XVF3800 si présent)", self.mic_menu, checkable=True)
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
        try:
            self.recorder.device = audio.find_input_device(name)
            dev_name = (audio.sd.query_devices(self.recorder.device)["name"]
                        if self.recorder.device is not None else "périphérique par défaut")
        except Exception as e:  # noqa: BLE001
            self.recorder.device = None
            dev_name = f"indisponible ({e})"
        version = xvf3800.read_version()
        xvf = f" — XVF3800 détecté (firmware {version})" if version else " — XVF3800 non détecté"
        self.mic_info = f"Microphone : {dev_name}{xvf}"
        self._set_status(self.mic_info)

    def _load_model_async(self) -> None:
        self._set_status(f"Chargement du modèle de reconnaissance vocale « {self.stt.model_size} »… "
                         "(le premier lancement télécharge le modèle)")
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
            self._set_status("Échec du chargement du modèle de reconnaissance vocale")
            QMessageBox.warning(self, "Reconnaissance vocale",
                                f"Impossible de charger le modèle « {self.stt.model_size} » :\n{error}")
        else:
            self._set_status(f"Prêt. {getattr(self, 'mic_info', '')}")

    def _change_model(self, size: str) -> None:
        if size == self.settings.model_size:
            return
        if self.busy:
            QMessageBox.information(self, "Modèle", "Attendez la fin de l'analyse en cours.")
            return
        self.settings.model_size = size
        self.settings.save()
        self.stt = SpeechToText(size)
        self._load_model_async()

    def _about(self) -> None:
        QMessageBox.about(
            self, "À propos de ParkinsonAide",
            "<b>ParkinsonAide</b><br>Aide à l'entraînement de la parole pour les personnes "
            "atteintes de la maladie de Parkinson.<br><br>"
            "Reconnaissance vocale : faster-whisper (OpenAI Whisper, open source, licence MIT).<br>"
            "Microphone conseillé : Seeed Studio ReSpeaker XVF3800.")
