"""
Module d'amélioration visuelle des documents.
Projet DocuScan
Auteur : Sofia Hazime
"""

import cv2
import numpy as np


def to_grayscale(image):
    """Convertit une image BGR en niveaux de gris."""

    if image is None or image.size == 0:
        raise ValueError("Image invalide")

    if image.ndim == 2:
        return image.copy()

    return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)


def enhance_contrast(gray_image, clip_limit=2.0, grid_size=(8, 8)):
    """Améliore le contraste local avec CLAHE."""

    if gray_image.ndim != 2 or gray_image.dtype != np.uint8:
        raise ValueError("Une image grayscale uint8 est nécessaire")

    clahe = cv2.createCLAHE(
        clipLimit=clip_limit,
        tileGridSize=grid_size
    )

    enhanced_image = clahe.apply(gray_image)

    return enhanced_image


def adaptive_binarization(image, block_size=31, c=10):
    """Transforme une image grayscale en image binaire."""

    if image.ndim != 2 or image.dtype != np.uint8:
        raise ValueError("Une image grayscale uint8 est nécessaire")

    if block_size < 3 or block_size % 2 == 0:
        raise ValueError("block_size doit être impair et supérieur à 1")

    binary_image = cv2.adaptiveThreshold(
        image,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        block_size,
        c
    )

    return binary_image