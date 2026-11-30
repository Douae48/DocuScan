
import cv2
import numpy as np
import pytest

from src.detection import (
    detect_edges,
    detect_lines,
    draw_lines,
    close_edges,
    reinforce_edges,
    find_document_contour,
    detect_document,
    detect_document_otsu,
    detect_document_robust,
    detect_document_final,
    draw_document
)


# ==========================================
# Test fixtures
# ==========================================

@pytest.fixture
def document_image():

    image = np.zeros(
        (600, 800, 3),
        dtype=np.uint8
    )

    corners = np.array(
        [
            [220, 100],
            [580, 120],
            [620, 500],
            [180, 480]
        ],
        dtype=np.int32
    )

    cv2.fillConvexPoly(
        image,
        corners,
        (255, 255, 255)
    )

    return image


@pytest.fixture
def blank_image():

    return np.zeros(
        (600, 800, 3),
        dtype=np.uint8
    )


@pytest.fixture
def edge_image(document_image):

    return detect_edges(document_image)


# ==========================================
# Canny Edge Detection
# ==========================================

def test_detect_edges_shape(document_image):

    edges = detect_edges(document_image)

    assert edges.shape == (600, 800)
    assert edges.dtype == np.uint8


def test_detect_edges_binary(document_image):

    edges = detect_edges(document_image)

    assert set(np.unique(edges)).issubset(
        {0, 255}
    )


def test_detect_edges_non_empty(document_image):

    edges = detect_edges(document_image)

    assert np.count_nonzero(edges) > 0


def test_detect_edges_blank_image(blank_image):

    edges = detect_edges(blank_image)

    assert np.count_nonzero(edges) == 0


@pytest.mark.parametrize(
    "low, high",
    [
        (-1, 150),
        (150, 50),
        (50, 50),
        (50, 300)
    ]
)
def test_invalid_canny_thresholds(
    document_image,
    low,
    high
):

    with pytest.raises(ValueError):

        detect_edges(
            document_image,
            low_threshold=low,
            high_threshold=high
        )


# ==========================================
# Hough Transform
# ==========================================

def test_detect_lines(edge_image):

    lines = detect_lines(edge_image)

    assert lines.ndim == 2
    assert lines.shape[1] == 4
    assert len(lines) > 0


def test_detect_lines_blank_image():

    edges = np.zeros(
        (600, 800),
        dtype=np.uint8
    )

    lines = detect_lines(edges)

    assert lines.shape == (0, 4)


def test_detect_lines_invalid_channels(
    document_image
):

    with pytest.raises(ValueError):

        detect_lines(document_image)


@pytest.mark.parametrize(
    "parameters",
    [
        {"threshold": 0},
        {"min_line_length": 0},
        {"max_line_gap": -1}
    ]
)
def test_invalid_hough_parameters(
    edge_image,
    parameters
):

    with pytest.raises(ValueError):

        detect_lines(
            edge_image,
            **parameters
        )


def test_draw_lines(document_image, edge_image):

    lines = detect_lines(edge_image)

    result = draw_lines(
        document_image,
        lines
    )

    assert result.shape == document_image.shape

    assert not np.array_equal(
        result,
        document_image
    )


# ==========================================
# Morphological closing
# ==========================================

def test_close_edges_shape(edge_image):

    result = close_edges(edge_image)

    assert result.shape == edge_image.shape
    assert result.dtype == np.uint8


def test_close_edges_fills_gap():

    edges = np.zeros(
        (100, 100),
        dtype=np.uint8
    )

    edges[50, 10:45] = 255
    edges[50, 49:90] = 255

    result = close_edges(
        edges,
        kernel_size=7,
        iterations=1
    )

    assert result[50, 46] == 255


@pytest.mark.parametrize(
    "kernel_size",
    [0, 1, 2, 4, 6]
)
def test_invalid_closing_kernel(
    edge_image,
    kernel_size
):

    with pytest.raises(ValueError):

        close_edges(
            edge_image,
            kernel_size=kernel_size
        )


def test_invalid_closing_iterations(edge_image):

    with pytest.raises(ValueError):

        close_edges(
            edge_image,
            iterations=0
        )


# ==========================================
# Edge reinforcement
# ==========================================

def test_reinforce_edges(edge_image):

    lines = detect_lines(edge_image)

    reinforced = reinforce_edges(
        edge_image,
        lines
    )

    assert reinforced.shape == edge_image.shape

    assert np.count_nonzero(
        reinforced
    ) >= np.count_nonzero(edge_image)


def test_reinforce_edges_preserves_input(
    edge_image
):

    original = edge_image.copy()

    lines = detect_lines(edge_image)

    reinforce_edges(
        edge_image,
        lines
    )

    assert np.array_equal(
        edge_image,
        original
    )


# ==========================================
# Quadrilateral detection
# ==========================================

def test_find_document_contour():

    mask = np.zeros(
        (600, 800),
        dtype=np.uint8
    )

    cv2.rectangle(
        mask,
        (200, 100),
        (600, 500),
        255,
        -1
    )

    corners = find_document_contour(mask)

    assert corners is not None
    assert corners.shape == (4, 2)
    assert corners.dtype == np.float32


def test_find_document_contour_blank():

    mask = np.zeros(
        (600, 800),
        dtype=np.uint8
    )

    assert find_document_contour(mask) is None


def test_find_document_contour_small_object():

    mask = np.zeros(
        (600, 800),
        dtype=np.uint8
    )

    cv2.rectangle(
        mask,
        (10, 10),
        (20, 20),
        255,
        -1
    )

    assert find_document_contour(mask) is None


def test_invalid_area_ratios(edge_image):

    with pytest.raises(ValueError):

        find_document_contour(
            edge_image,
            min_area_ratio=0.8,
            max_area_ratio=0.2
        )


# ==========================================
# Complete detection pipeline
# ==========================================

def test_detect_document(document_image):

    corners = detect_document(document_image)

    assert corners is not None
    assert corners.shape == (4, 2)
    assert corners.dtype == np.float32


def test_detect_document_blank(blank_image):

    assert detect_document(blank_image) is None


def test_detect_document_invalid_image():

    with pytest.raises(ValueError):

        detect_document(None)


# ==========================================
# Robust detection
# ==========================================

def test_robust_detection(document_image):

    corners, method = detect_document_robust(
        document_image
    )

    assert corners is not None
    assert corners.shape == (4, 2)

    assert method in (
        "primary",
        "strong_closing",
        "otsu"
    )


def test_robust_detection_blank(blank_image):

    corners, method = detect_document_robust(
        blank_image
    )

    assert corners is None
    assert method == "failed"


# ==========================================
# Final interface for perspective correction
# ==========================================

def test_final_detection_interface(document_image):

    corners = detect_document_final(
        document_image
    )

    assert corners is not None
    assert corners.shape == (4, 2)
    assert corners.dtype == np.float32


def test_final_interface_consistency(
    document_image
):

    robust_corners, _ = detect_document_robust(
        document_image
    )

    final_corners = detect_document_final(
        document_image
    )

    assert robust_corners is not None
    assert final_corners is not None

    assert np.allclose(
        robust_corners,
        final_corners
    )


def test_final_detection_blank(blank_image):

    assert detect_document_final(
        blank_image
    ) is None


def test_final_corners_inside_image(document_image):

    corners = detect_document_final(
        document_image
    )

    assert corners is not None

    height, width = document_image.shape[:2]

    assert np.all(corners[:, 0] >= 0)
    assert np.all(corners[:, 0] < width)

    assert np.all(corners[:, 1] >= 0)
    assert np.all(corners[:, 1] < height)


def test_detection_preserves_original(
    document_image
):

    original = document_image.copy()

    detect_document_final(document_image)

    assert np.array_equal(
        document_image,
        original
    )


# ==========================================
# Document visualization
# ==========================================

def test_draw_document(document_image):

    corners = detect_document_final(
        document_image
    )

    assert corners is not None

    result = draw_document(
        document_image,
        corners
    )

    assert result.shape == document_image.shape

    assert not np.array_equal(
        result,
        document_image
    )


def test_draw_document_without_corners(
    document_image
):

    result = draw_document(
        document_image,
        None
    )

    assert np.array_equal(
        result,
        document_image
    )
