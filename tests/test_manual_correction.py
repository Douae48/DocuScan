import numpy as np
import pytest

from src.manual_correction import initial_corners, validate_corners
from src.pipeline import process_document


@pytest.fixture
def image():
    return np.zeros((101, 201, 3), dtype=np.uint8)


def test_fallback_frame(image):
    frame = initial_corners(image)
    np.testing.assert_allclose(frame, [[10, 5], [190, 5], [190, 95], [10, 95]])
    assert frame.dtype == np.float32


def test_detection_is_ordered_without_modifying_original(image):
    detected = np.array([[200, 100], [0, 0], [0, 100], [200, 0]])
    frame = initial_corners(image, detected)
    np.testing.assert_array_equal(frame, [[0, 0], [200, 0], [200, 100], [0, 100]])
    frame[0] = [10, 10]
    np.testing.assert_array_equal(detected[1], [0, 0])


@pytest.mark.parametrize("mode", ["color", "grayscale", "binary"])
def test_manual_selection_uses_existing_pipeline(image, mode):
    points = [[0, 0], [120, 0], [120, 80], [0, 80]]
    corners = validate_corners(image, points)
    assert process_document(image, corners, mode).shape[:2] == (80, 120)


@pytest.mark.parametrize("point", [
    [-1, 0], [201, 0], [0, 101], [np.nan, 0], [np.inf, 1],
    [100, 0], [75, 75], [120, 50],
])
def test_invalid_selection(image, point):
    with pytest.raises(ValueError):
        validate_corners(image, [point, [100, 0], [100, 100], [0, 100]])


def test_incomplete_selection(image):
    with pytest.raises(ValueError):
        validate_corners(image, [[10, 10], [30, 10], [10, 30]])
