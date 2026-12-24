"""Conversion et export du scan en mémoire, à partir du rendu OpenCV."""

from io import BytesIO

import cv2
from PIL import Image


def pil(img):
    if img.ndim == 3:
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    return Image.fromarray(img)


def export(img, fmt):
    """Exporter le rendu à sa résolution complète, rotation déjà appliquée."""
    image = pil(img)
    if fmt in ("JPEG", "PDF"):
        image = image.convert("RGB")
    options = {"quality": 95} if fmt == "JPEG" else {}
    buffer = BytesIO()
    image.save(buffer, format=fmt, **options)
    return buffer.getvalue()
