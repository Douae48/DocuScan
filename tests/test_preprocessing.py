
import cv2
import numpy as np
import pytest

from src.preprocessing import (
    validate_image,
    convert_to_grayscale,
    apply_gaussian_blur,
    preprocess_image
)


# ==========================================
# Test fixtures
# ==========================================

@pytest.fixture
def color_image():
    image = np.zeros((200, 300, 3), dtype=np.uint8)

    cv2.rectangle(
        image,
        (50, 40),
        (250, 160),
        (255, 255, 255),
        -1
    )

    return image


@pytest.fixture
def gray_image(color_image):
    return cv2.cvtColor(
        color_image,
        cv2.COLOR_BGR2GRAY
    )


# ==========================================
# Image validation tests
# ==========================================

def test_validate_valid_image(color_image):
    assert validate_image(color_image) is None


def test_validate_none_image():
    with pytest.raises(ValueError):
        validate_image(None)


def test_validate_invalid_type():
    with pytest.raises(TypeError):
        validate_image("invalid_image")


def test_validate_empty_image():
    image = np.array([], dtype=np.uint8)

    with pytest.raises(ValueError):
        validate_image(image)


def test_validate_invalid_dtype():
    image = np.zeros(
        (100, 100),
        dtype=np.float32
    )

    with pytest.raises(ValueError):
        validate_image(image)


def test_validate_invalid_dimensions():
    image = np.zeros(100, dtype=np.uint8)

    with pytest.raises(ValueError):
        validate_image(image)


def test_validate_invalid_channels():
    image = np.zeros(
        (100, 100, 2),
        dtype=np.uint8
    )

    with pytest.raises(ValueError):
        validate_image(image)


# ==========================================
# Grayscale conversion tests
# ==========================================

def test_convert_bgr_to_grayscale(color_image):
    gray = convert_to_grayscale(color_image)

    assert gray.ndim == 2
    assert gray.shape == (200, 300)
    assert gray.dtype == np.uint8

    expected = cv2.cvtColor(
        color_image,
        cv2.COLOR_BGR2GRAY
    )

    assert np.array_equal(gray, expected)


def test_convert_bgra_to_grayscale(color_image):
    bgra = cv2.cvtColor(
        color_image,
        cv2.COLOR_BGR2BGRA
    )

    gray = convert_to_grayscale(bgra)

    assert gray.shape == (200, 300)
    assert gray.dtype == np.uint8


def test_grayscale_image_unchanged(gray_image):
    result = convert_to_grayscale(gray_image)

    assert np.array_equal(result, gray_image)
    assert result is not gray_image


# ==========================================
# Gaussian blur tests
# ==========================================

def test_gaussian_blur_shape(gray_image):
    blurred = apply_gaussian_blur(gray_image)

    assert blurred.shape == gray_image.shape
    assert blurred.dtype == np.uint8


def test_gaussian_blur_smoothing(gray_image):
    blurred = apply_gaussian_blur(
        gray_image,
        kernel_size=5
    )

    assert not np.array_equal(
        blurred,
        gray_image
    )


@pytest.mark.parametrize(
    "kernel_size",
    [0, 1, 2, 4, 6]
)
def test_invalid_gaussian_kernel(
    gray_image,
    kernel_size
):
    with pytest.raises(ValueError):
        apply_gaussian_blur(
            gray_image,
            kernel_size=kernel_size
        )


def test_invalid_gaussian_sigma(gray_image):
    with pytest.raises(ValueError):
        apply_gaussian_blur(
            gray_image,
            sigma=-1
        )


# ==========================================
# Complete preprocessing tests
# ==========================================

def test_preprocessing_pipeline(color_image):
    result = preprocess_image(color_image)

    assert result.ndim == 2
    assert result.shape == (200, 300)
    assert result.dtype == np.uint8

    expected = cv2.GaussianBlur(
        cv2.cvtColor(
            color_image,
            cv2.COLOR_BGR2GRAY
        ),
        (5, 5),
        0
    )

    assert np.array_equal(result, expected)


def test_preprocessing_preserves_original(color_image):
    original = color_image.copy()

    preprocess_image(color_image)

    assert np.array_equal(
        color_image,
        original
    )


def test_preprocessing_invalid_image():
    with pytest.raises(ValueError):
        preprocess_image(None)
