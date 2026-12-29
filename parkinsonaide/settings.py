"""Paramètres persistants (dernier fichier utilisé, modèle de reconnaissance, micro, audio)."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path


def app_dir() -> Path:
    base = os.environ.get("APPDATA") or str(Path.home() / ".config")
    d = Path(base) / "ParkinsonAide"
    d.mkdir(parents=True, exist_ok=True)
    return d


SETTINGS_FILE = app_dir() / "settings.json"

# Valeurs par défaut de Réglages → Audio (voir Docs/FD.md), enregistrées dans settings.json.
# Audio_Treshold : niveau RMS du micro (0.0 à 1.0, pleine échelle = 1.0) au-dessus duquel le
# patient parle assez fort. Audio_Min / Audio_Max : plage de Slider_Audio.
# Audio_Gain : AUDIO_MGR_MIC_GAIN envoyé au ReSpeaker XVF3800 au démarrage.
AUDIO_THRESHOLD = 0.090
AUDIO_MIN = 0.000
AUDIO_MAX = 0.350
AUDIO_GAIN = 100.00

@dataclass
class Settings:
    last_file: str = ""
    # Modèle Whisper : tiny, base, small, medium, large-v3 (plus grand = plus précis mais plus lent)
    model_size: str = "small"
    # Nom (ou partie du nom) du périphérique d'entrée ; vide = recherche du XVF3800 puis défaut
    input_device: str = ""
    # Langue de l'interface et de la reconnaissance vocale : "fr", "nl", "de" ou "en"
    language: str = "fr"
    # Donation_Done : mis à vrai quand le fichier Donation.Done est trouvé ; tant qu'il est faux,
    # l'écran Donation s'affiche au démarrage et le menu Fichier est réduit
    donation_done: bool = False
    # Réglages → Audio
    audio_threshold: float = AUDIO_THRESHOLD
    audio_min: float = AUDIO_MIN
    audio_max: float = AUDIO_MAX
    audio_gain: float = AUDIO_GAIN
    extra: dict = field(default_factory=dict)

    @classmethod
    def load(cls) -> "Settings":
        try:
            data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
            known = {k: v for k, v in data.items() if k in cls.__dataclass_fields__}
            return cls(**known)
        except (OSError, ValueError, TypeError):
            return cls()

    def save(self) -> None:
        try:
            SETTINGS_FILE.write_text(json.dumps(asdict(self), indent=2, ensure_ascii=False), encoding="utf-8")
        except OSError:
            pass
