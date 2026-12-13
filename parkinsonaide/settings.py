"""Paramètres persistants (dernier fichier utilisé, modèle de reconnaissance, micro)."""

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

# Audio_Treshold par défaut : niveau RMS du micro (0.0 à 1.0, pleine échelle = 1.0) au-dessus
# duquel l'exercice 1 considère que le patient parle assez fort. 0.1 ≈ -20 dBFS.
# Réglable dans Réglages → Seuil du niveau audio, et enregistré dans settings.json.
AUDIO_THRESHOLD = 0.1


@dataclass
class Settings:
    last_file: str = ""
    # Modèle Whisper : tiny, base, small, medium, large-v3 (plus grand = plus précis mais plus lent)
    model_size: str = "small"
    # Nom (ou partie du nom) du périphérique d'entrée ; vide = recherche du XVF3800 puis défaut
    input_device: str = ""
    # Langue de l'interface et de la reconnaissance vocale : "fr" ou "nl"
    language: str = "fr"
    # Dernier exercice affiché : 1 ou 2
    exercise: int = 2
    # Audio_Treshold de l'exercice 1
    audio_threshold: float = AUDIO_THRESHOLD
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
