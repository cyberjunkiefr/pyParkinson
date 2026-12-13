"""Enregistrement et lecture audio (sounddevice)."""

from __future__ import annotations

import threading
from pathlib import Path

import numpy as np
import sounddevice as sd
import soundfile as sf

TARGET_RATE = 16000  # fréquence attendue par Whisper
XVF_NAME_HINTS = ("respeaker", "xvf3800", "xvf 3800", "seeed")


def list_input_devices() -> list[tuple[int, str]]:
    """Liste (index, nom) des entrées audio d'une seule API hôte, pour éviter les doublons.

    Sous Windows on préfère WASAPI : MME tronque les noms à 31 caractères.
    """
    default_api = None
    try:
        for i, api in enumerate(sd.query_hostapis()):
            if "wasapi" in api["name"].lower():
                default_api = i
                break
        if default_api is None and isinstance(sd.default.hostapi, int):
            default_api = sd.default.hostapi
    except Exception:
        pass
    devices = []
    for i, dev in enumerate(sd.query_devices()):
        if dev["max_input_channels"] <= 0:
            continue
        if default_api is not None and dev["hostapi"] != default_api:
            continue
        devices.append((i, dev["name"]))
    return devices


def find_input_device(preferred: str = "") -> int | None:
    """Retourne l'index du périphérique d'entrée : préféré, sinon XVF3800, sinon défaut (None)."""
    devices = list_input_devices()
    if preferred:
        for i, name in devices:
            if preferred.lower() in name.lower():
                return i
    for i, name in devices:
        if any(h in name.lower() for h in XVF_NAME_HINTS):
            return i
    return None


def _resample(audio: np.ndarray, src_rate: int, dst_rate: int) -> np.ndarray:
    if src_rate == dst_rate or audio.size == 0:
        return audio
    n_out = int(round(audio.size * dst_rate / src_rate))
    x_old = np.linspace(0.0, 1.0, num=audio.size, endpoint=False)
    x_new = np.linspace(0.0, 1.0, num=n_out, endpoint=False)
    return np.interp(x_new, x_old, audio).astype(np.float32)


class Recorder:
    def __init__(self) -> None:
        self.device: int | None = None
        self._stream: sd.InputStream | None = None
        self._chunks: list[np.ndarray] = []
        self._lock = threading.Lock()
        self._rate = TARGET_RATE
        self._level = 0.0

    @property
    def recording(self) -> bool:
        return self._stream is not None

    @property
    def level(self) -> float | None:
        """Audio_Level pendant l'enregistrement (RMS du dernier bloc, 0.0 à 1.0), sinon None."""
        return self._level if self._stream is not None else None

    def _pick_rate(self) -> int:
        try:
            sd.check_input_settings(device=self.device, channels=1, samplerate=TARGET_RATE, dtype="float32")
            return TARGET_RATE
        except Exception:
            info = sd.query_devices(self.device if self.device is not None else sd.default.device[0])
            return int(info["default_samplerate"])

    def start(self) -> None:
        if self._stream is not None:
            return
        self._chunks = []
        self._rate = self._pick_rate()
        self._level = 0.0

        def callback(indata, frames, time_info, status):  # noqa: ARG001
            block = indata[:, 0].copy()
            self._level = float(np.sqrt(np.mean(np.square(block)))) if block.size else 0.0
            with self._lock:
                self._chunks.append(block)

        self._stream = sd.InputStream(device=self.device, channels=1, samplerate=self._rate,
                                      dtype="float32", callback=callback)
        self._stream.start()

    def stop(self) -> np.ndarray:
        """Arrête l'enregistrement et retourne l'audio mono float32 à 16 kHz."""
        stream, self._stream = self._stream, None
        if stream is not None:
            stream.stop()
            stream.close()
        with self._lock:
            audio = np.concatenate(self._chunks) if self._chunks else np.zeros(0, np.float32)
            self._chunks = []
        return _resample(audio, self._rate, TARGET_RATE)


class LevelMeter:
    """Mesure en continu le niveau du micro (Audio_Level) : RMS du dernier bloc, 0.0 à 1.0."""

    BLOCK_SECONDS = 0.05

    def __init__(self) -> None:
        self._stream: sd.InputStream | None = None
        self._level: float | None = None

    @property
    def level(self) -> float | None:
        """Dernier niveau mesuré, ou None si le micro n'est pas ouvert."""
        return self._level if self._stream is not None else None

    def start(self, device: int | None) -> None:
        if self._stream is not None:
            return
        self._level = 0.0

        def callback(indata, frames, time_info, status):  # noqa: ARG001
            self._level = float(np.sqrt(np.mean(np.square(indata[:, 0]))))

        try:
            info = sd.query_devices(device if device is not None else sd.default.device[0])
            rate = int(info["default_samplerate"])
            self._stream = sd.InputStream(device=device, channels=1, samplerate=rate, dtype="float32",
                                          blocksize=int(rate * self.BLOCK_SECONDS), callback=callback)
            self._stream.start()
        except Exception:
            self._stream = None

    def stop(self) -> None:
        stream, self._stream = self._stream, None
        if stream is not None:
            try:
                stream.stop()
                stream.close()
            except Exception:
                pass


def save_wav(path: Path, audio: np.ndarray, rate: int = TARGET_RATE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(path), audio, rate, subtype="PCM_16")


def play_wav(path: Path) -> None:
    data, rate = sf.read(str(path), dtype="float32")
    sd.stop()
    sd.play(data, rate)
