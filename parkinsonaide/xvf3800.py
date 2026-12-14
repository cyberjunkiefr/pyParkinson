"""Accès minimal au ReSpeaker XVF3800 via les commandes de contrôle USB
(d'après Docs/respeaker_get_doa.py et Docs/xvf_host.py)."""

from __future__ import annotations

import struct
import sys

VID, PID = 0x2886, 0x001A
TIMEOUT_MS = 1000

# nom: (resid, cmdid, longueur, accès, type)
PARAMETERS = {
    "VERSION": (48, 0, 3, "ro", "uint8"),
    "DOA_VALUE": (20, 18, 4, "ro", "uint16"),
    "PP_AGCONOFF": (17, 10, 1, "rw", "int32"),
    "AUDIO_MGR_MIC_GAIN": (35, 0, 1, "rw", "float"),
}


def _open():
    """Retourne le périphérique USB du XVF3800, ou None s'il n'est pas branché."""
    if sys.platform.startswith("win"):
        import libusb_package
        return libusb_package.find(idVendor=VID, idProduct=PID)
    import usb.core
    return usb.core.find(idVendor=VID, idProduct=PID)


def _read_version(dev) -> str:
    import usb.util
    resid, cmdid, length, _, _ = PARAMETERS["VERSION"]
    resp = dev.ctrl_transfer(
        usb.util.CTRL_IN | usb.util.CTRL_TYPE_VENDOR | usb.util.CTRL_RECIPIENT_DEVICE,
        0, 0x80 | cmdid, resid, length + 1, TIMEOUT_MS)
    return ".".join(str(v) for v in resp.tolist()[1:])


def _write(dev, name: str, value: float | int) -> None:
    import usb.util
    resid, cmdid, _, access, kind = PARAMETERS[name]
    if access != "rw":
        raise ValueError(f"{name} is read-only")
    payload = struct.pack("<f", float(value)) if kind == "float" else struct.pack("<i", int(value))
    dev.ctrl_transfer(
        usb.util.CTRL_OUT | usb.util.CTRL_TYPE_VENDOR | usb.util.CTRL_RECIPIENT_DEVICE,
        0, cmdid, resid, payload, TIMEOUT_MS)


def read_version() -> str | None:
    """Retourne la version du firmware (ex. « 2.0.5 ») ou None si le micro n'est pas trouvé."""
    try:
        import usb.util
        dev = _open()
        if dev is None:
            return None
        try:
            return _read_version(dev)
        finally:
            usb.util.dispose_resources(dev)
    except Exception:
        return None


def configure(mic_gain: float) -> tuple[str | None, bool]:
    """Au démarrage (Docs/FD.md) : si le XVF3800 est branché, PP_AGCONOFF = 0 (AGC coupé) et
    AUDIO_MGR_MIC_GAIN = Audio_Gain.

    Retourne (version du firmware ou None si absent, True si les réglages ont été appliqués).
    """
    try:
        import usb.util
        dev = _open()
    except Exception:
        return None, False
    if dev is None:
        return None, False
    try:
        try:
            version = _read_version(dev)
        except Exception:
            version = "?"
        try:
            _write(dev, "PP_AGCONOFF", 0)
            _write(dev, "AUDIO_MGR_MIC_GAIN", mic_gain)
            return version, True
        except Exception:
            return version, False
    finally:
        usb.util.dispose_resources(dev)
