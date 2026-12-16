"""
Pipeline de traitement des documents.
Projet DocuScan
Auteur : Sofia Hazime
"""

from src.transformation import correct_perspective

from src.enhancement import (
    to_grayscale,
    enhance_contrast,
    adaptive_binarization
)


def process_document(image, corners, mode="color"):
    """Corrige et améliore un document à partir de ses coins."""

    if mode not in ("color", "grayscale", "binary"):
        raise ValueError("Mode de traitement invalide")

    corrected = correct_perspective(image, corners)

    if mode == "color":
        return corrected

    gray = to_grayscale(corrected)

    enhanced = enhance_contrast(gray)

    if mode == "grayscale":
        return enhanced

    return adaptive_binarization(enhanced)


def scan_document(image, mode="color"):
    """Détecte automatiquement et traite un document."""

    from src.detection import detect_document_final

    if image is None or image.size == 0:
        raise ValueError("Image invalide")

    corners = detect_document_final(image)

    if corners is None:
        raise ValueError("Aucun document détecté")

    return process_document(image, corners, mode)