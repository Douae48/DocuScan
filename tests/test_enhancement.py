"""
Tests unitaires du module d'amélioration visuelle.
Auteur : Sofia Hazime
"""

import numpy as np
import pytest

from src.enhancement import (
    to_grayscale,
    enhance_contrast,
    adaptive_binarization
)


def test_to_grayscale():

    image = np.zeros(
        (100, 200, 3), dtype=np.uint8
    )

    result = to_grayscale(image)

    assert result.shape == (100, 200)
    assert result.ndim == 2


def test_already_grayscale():

    image = np.full(
        (100, 200), 150, dtype=np.uint8
    )

    result = to_grayscale(image)

    np.testing.assert_array_equal(result, image)


def test_invalid_image():

    with pytest.raises(ValueError):
        to_grayscale(None)


def test_clahe_dimensions():

    image = np.full(
        (100, 200), 150, dtype=np.uint8
    )

    result = enhance_contrast(image)

    assert result.shape == image.shape
    assert result.dtype == np.uint8


def test_clahe_invalid_channels():

    image = np.zeros(
        (100, 200, 3), dtype=np.uint8
    )

    with pytest.raises(ValueError):
        enhance_contrast(image)


def test_binary_values():

    image = np.tile(
        np.arange(256, dtype=np.uint8),
        (100, 1)
    )

    result = adaptive_binarization(image)

    assert np.all(
        np.isin(np.unique(result), [0, 255])
    )


def test_binary_dimensions():

    image = np.full(
        (100, 200), 150, dtype=np.uint8
    )

    result = adaptive_binarization(image)

    assert result.shape == image.shape
    assert result.dtype == np.uint8


def test_invalid_block_size():

    image = np.zeros(
        (100, 200), dtype=np.uint8
    )

    with pytest.raises(ValueError):
        adaptive_binarization(
            image, block_size=10
        )


def test_binary_invalid_channels():

    image = np.zeros(
        (100, 200, 3), dtype=np.uint8
    )

    with pytest.raises(ValueError):
        adaptive_binarization(image)