"""Reconnaissance vocale en français, néerlandais, allemand ou anglais avec faster-whisper (open source, licence MIT).

Le modèle est téléchargé automatiquement au premier lancement puis mis en cache.
"""

from __future__ import annotations

import os
import sys
import threading
from pathlib import Path

import numpy as np


def _add_nvidia_dll_dirs() -> None:
    """Rend visibles les DLL CUDA installées via pip (nvidia-cublas-cu12, nvidia-cudnn-cu12)."""
    if sys.platform != "win32":
        return
    for base in map(Path, sys.path):
        nvidia = base / "nvidia"
        if not nvidia.is_dir():
            continue
        for bin_dir in nvidia.glob("*/bin"):
            try:
                os.add_dll_directory(str(bin_dir))
            except OSError:
                pass
            os.environ["PATH"] = str(bin_dir) + os.pathsep + os.environ.get("PATH", "")


def _is_cuda_error(exc: Exception) -> bool:
    msg = str(exc).lower()
    return any(k in msg for k in ("cublas", "cudnn", "cuda", ".dll", "cannot be loaded"))


class SpeechToText:
    def __init__(self, model_size: str = "small", language: str = "fr") -> None:
        self.model_size = model_size
        self.language = language          # code Whisper : "fr", "nl", "de" ou "en"
        self._model = None
        self._lock = threading.Lock()

    @property
    def ready(self) -> bool:
        return self._model is not None

    def load(self) -> None:
        with self._lock:
            if self._model is not None:
                return
            _add_nvidia_dll_dirs()
            from faster_whisper import WhisperModel

            try:
                self._model = WhisperModel(self.model_size, device="auto", compute_type="int8")
            except Exception:
                self._model = WhisperModel(self.model_size, device="cpu", compute_type="int8")

    def _use_cpu(self) -> None:
        from faster_whisper import WhisperModel

        with self._lock:
            self._model = WhisperModel(self.model_size, device="cpu", compute_type="int8")

    def transcribe(self, audio: np.ndarray) -> str:
        try:
            return self._transcribe(audio)
        except RuntimeError as exc:
            # GPU détecté mais bibliothèques CUDA (cuBLAS/cuDNN) absentes : repli sur le CPU.
            if not _is_cuda_error(exc):
                raise
            self._use_cpu()
            return self._transcribe(audio)

    def _transcribe(self, audio: np.ndarray) -> str:
        if audio.size < 1600:  # moins de 0,1 s
            return ""
        self.load()
        # Pas d'« initial_prompt » avec la phrase attendue : le résultat doit refléter
        # ce qui a réellement été prononcé.
        segments, _ = self._model.transcribe(
            audio, language=self.language, beam_size=5, vad_filter=True,
            condition_on_previous_text=False,
        )
        return " ".join(s.text.strip() for s in segments).strip()
