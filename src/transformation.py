"""
Module de correction géométrique des documents.
Projet DocuScan
Auteur : Sofia Hazime
"""

import cv2
import numpy as np


def order_points(points):
    """Ordonne les coins dans l'ordre TL, TR, BR, BL."""

    points = np.asarray(points, dtype=np.float32)

    if points.shape != (4, 2):
        raise ValueError("Quatre coins sont nécessaires")

    if not np.isfinite(points).all():
        raise ValueError("Coordonnées invalides")

    if len(np.unique(points, axis=0)) != 4:
        raise ValueError("Les coins doivent être distincts")

    center = np.mean(points, axis=0)

    angles = np.arctan2(
        points[:, 1] - center[1],
        points[:, 0] - center[0]
    )

    ordered = points[np.argsort(angles)]

    top_indices = np.argsort(ordered[:, 1])[:2]

    start = top_indices[
        np.argmin(ordered[top_indices, 0])
    ]

    ordered = np.roll(ordered, -start, axis=0)

    if not cv2.isContourConvex(ordered.reshape(-1, 1, 2)):
        raise ValueError("Quadrilatère non convexe ou dégénéré")

    return ordered.astype(np.float32)


def compute_dimensions(ordered_points):
    """Calcule les dimensions du document cible."""

    tl, tr, br, bl = ordered_points

    width_top = np.linalg.norm(tr - tl)
    width_bottom = np.linalg.norm(br - bl)

    height_left = np.linalg.norm(bl - tl)
    height_right = np.linalg.norm(br - tr)

    width = int(max(width_top, width_bottom))
    height = int(max(height_left, height_right))

    if width < 2 or height < 2:
        raise ValueError("Dimensions du document invalides")

    return width, height


def compute_homography(source_points, destination_points):
    """Calcule la matrice d'homographie."""

    H = cv2.getPerspectiveTransform(
        source_points,
        destination_points
    )

    return H


def correct_perspective(image, corners):
    """Redresse un document à partir de ses quatre coins."""

    if image is None or image.size == 0:
        raise ValueError("Image invalide")

    ordered = order_points(corners)

    width, height = compute_dimensions(ordered)

    destination = np.array([
        [0, 0],
        [width - 1, 0],
        [width - 1, height - 1],
        [0, height - 1]
    ], dtype=np.float32)

    H = compute_homography(ordered, destination)

    corrected = cv2.warpPerspective(
        image,
        H,
        (width, height)
    )

    return corrected