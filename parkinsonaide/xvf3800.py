"""Accès minimal au ReSpeaker XVF3800 via les commandes de contrôle USB
(d'après Docs/respeaker_get_doa.py)."""

from __future__ import annotations

import sys

VID, PID = 0x2886, 0x001A

# nom: (resid, cmdid, longueur, accès, type)
PARAMETERS = {
    "VERSION": (48, 0, 3, "ro", "uint8"),
    "DOA_VALUE": (20, 18, 4, "ro", "uint16"),
}


def read_version() -> str | None:
    """Retourne la version du firmware (ex. « 2.0.5 ») ou None si le micro n'est pas trouvé."""
    try:
        import usb.util
        if sys.platform.startswith("win"):
            import libusb_package
            dev = libusb_package.find(idVendor=VID, idProduct=PID)
        else:
            import usb.core
            dev = usb.core.find(idVendor=VID, idProduct=PID)
        if dev is None:
            return None
        try:
            resid, cmdid, length, _, _ = PARAMETERS["VERSION"]
            resp = dev.ctrl_transfer(
                usb.util.CTRL_IN | usb.util.CTRL_TYPE_VENDOR | usb.util.CTRL_RECIPIENT_DEVICE,
                0, 0x80 | cmdid, resid, length + 1, 1000)
            values = resp.tolist()[1:]
            return ".".join(str(v) for v in values)
        finally:
            usb.util.dispose_resources(dev)
    except Exception:
        return None
