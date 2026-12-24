"""Préparation et validation des coins dans le repère de la photo originale."""

import cv2
import numpy as np

from src.transformation import order_points


def initial_corners(image, detected=None):
    """Partir du contour détecté ou d'un cadre à 5 % des bords."""
    if detected is not None:
        return order_points(detected)

    height, width = image.shape[:2]
    frame = np.array([[.05, .05], [.95, .05], [.95, .95], [.05, .95]])
    return (frame * [width - 1, height - 1]).astype(np.float32)


def validate_corners(image, points):
    """Vérifier le contour tracé avant tout réordonnancement des sommets."""
    corners = np.asarray(points, dtype=np.float32)
    height, width = image.shape[:2]
    if corners.shape != (4, 2) or not np.isfinite(corners).all():
        raise ValueError("Placez quatre coins valides.")
    if np.any(corners < 0) or np.any(corners > [width - 1, height - 1]):
        raise ValueError("Les coins doivent rester dans la photo.")
    if not cv2.isContourConvex(corners):
        raise ValueError("Écartez les coins et évitez de croiser les côtés.")
    return corners
