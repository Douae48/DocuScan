import cv2
import numpy as np


def validate_image(image: np.ndarray) -> None:
    """
    Validate the input image.
    """

    if image is None:
        raise ValueError("Input image is None")

    if not isinstance(image, np.ndarray):
        raise TypeError("Input must be a NumPy array")

    if image.size == 0:
        raise ValueError("Input image is empty")

    if image.dtype != np.uint8:
        raise ValueError("Image must have uint8 dtype")

    if image.ndim not in (2, 3):
        raise ValueError("Invalid image dimensions")

    if image.ndim == 3 and image.shape[2] not in (3, 4):
        raise ValueError("Invalid number of channels")


def convert_to_grayscale(image: np.ndarray) -> np.ndarray:
    """
    Convert a BGR or BGRA image to grayscale.
    """

    validate_image(image)

    if image.ndim == 2:
        return image.copy()

    if image.shape[2] == 4:
        return cv2.cvtColor(
            image,
            cv2.COLOR_BGRA2GRAY
        )

    return cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )


def apply_gaussian_blur(
    image: np.ndarray,
    kernel_size: int = 5,
    sigma: float = 0
) -> np.ndarray:
    """
    Reduce image noise using Gaussian smoothing.
    """

    validate_image(image)

    if kernel_size < 3 or kernel_size % 2 == 0:
        raise ValueError(
            "Kernel size must be odd and >= 3"
        )

    if sigma < 0:
        raise ValueError("Sigma must be non-negative")

    return cv2.GaussianBlur(
        image,
        (kernel_size, kernel_size),
        sigma
    )


def preprocess_image(
    image: np.ndarray,
    kernel_size: int = 5,
    sigma: float = 0
) -> np.ndarray:
    """
    Apply grayscale conversion and Gaussian smoothing.
    """

    gray = convert_to_grayscale(image)

    blurred = apply_gaussian_blur(
        gray,
        kernel_size=kernel_size,
        sigma=sigma
    )

    return blurred