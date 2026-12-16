"""
Tests unitaires du module de correction géométrique.
Auteur : Sofia Hazime
"""

import cv2
import numpy as np
import pytest

from src.transformation import (
    order_points,
    compute_dimensions,
    compute_homography,
    correct_perspective
)


def test_order_points():

    points = np.array([
        [290, 180],
        [75, 45],
        [45, 200],
        [255, 25]
    ], dtype=np.float32)

    expected = np.array([
        [75, 45],
        [255, 25],
        [290, 180],
        [45, 200]
    ], dtype=np.float32)

    np.testing.assert_array_equal(
        order_points(points), expected
    )


def test_invalid_number_of_points():

    with pytest.raises(ValueError):
        order_points([[0, 0], [10, 10]])


def test_duplicate_points():

    points = [
        [0, 0],
        [100, 0],
        [100, 100],
        [100, 100]
    ]

    with pytest.raises(ValueError):
        order_points(points)


def test_non_finite_points():

    points = [
        [0, 0],
        [100, 0],
        [100, 100],
        [np.nan, 100]
    ]

    with pytest.raises(ValueError):
        order_points(points)


def test_collinear_points():

    points = [
        [0, 0],
        [10, 10],
        [20, 20],
        [30, 30]
    ]

    with pytest.raises(ValueError):
        order_points(points)


def test_compute_dimensions():

    points = np.array([
        [0, 0],
        [200, 0],
        [200, 100],
        [0, 100]
    ], dtype=np.float32)

    width, height = compute_dimensions(points)

    assert width == 200
    assert height == 100


def test_compute_homography():

    source = np.array([
        [10, 10],
        [200, 20],
        [190, 150],
        [20, 140]
    ], dtype=np.float32)

    destination = np.array([
        [0, 0],
        [199, 0],
        [199, 149],
        [0, 149]
    ], dtype=np.float32)

    H = compute_homography(source, destination)

    assert H.shape == (3, 3)

    transformed = cv2.perspectiveTransform(
        source.reshape(-1, 1, 2), H
    ).reshape(-1, 2)

    np.testing.assert_allclose(
        transformed,
        destination,
        atol=1e-4
    )


def test_correct_perspective():

    image = np.full(
        (300, 400, 3), 255, dtype=np.uint8
    )

    corners = np.array([
        [50, 50],
        [250, 50],
        [250, 200],
        [50, 200]
    ], dtype=np.float32)

    result = correct_perspective(image, corners)

    assert result.shape == (150, 200, 3)
    assert result.dtype == np.uint8


def test_invalid_image():

    with pytest.raises(ValueError):
        correct_perspective(None, [])