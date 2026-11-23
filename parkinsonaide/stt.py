"""Reconnaissance vocale en français avec faster-whisper (open source, licence MIT).

Le modèle est téléchargé automatiquement au premier lancement puis mis en cache.
"""

from __future__ import annotations

import threading

import numpy as np


class SpeechToText:
    def __init__(self, model_size: str = "small") -> None:
        self.model_size = model_size
        self._model = None
        self._lock = threading.Lock()

    @property
    def ready(self) -> bool:
        return self._model is not None

    def load(self) -> None:
        with self._lock:
            if self._model is not None:
                return
            from faster_whisper import WhisperModel

            try:
                self._model = WhisperModel(self.model_size, device="auto", compute_type="int8")
            except Exception:
                self._model = WhisperModel(self.model_size, device="cpu", compute_type="int8")

    def transcribe(self, audio: np.ndarray) -> str:
        if audio.size < 1600:  # moins de 0,1 s
            return ""
        self.load()
        # Pas d'« initial_prompt » avec la phrase attendue : le résultat doit refléter
        # ce qui a réellement été prononcé.
        segments, _ = self._model.transcribe(
            audio, language="fr", beam_size=5, vad_filter=True,
            condition_on_previous_text=False,
        )
        return " ".join(s.text.strip() for s in segments).strip()
