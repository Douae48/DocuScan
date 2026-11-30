
import cv2
import numpy as np

from src.preprocessing import (
    validate_image,
    preprocess_image
)


# ==========================================
# Canny Edge Detection
# ==========================================

def detect_edges(
    image: np.ndarray,
    low_threshold: int = 50,
    high_threshold: int = 150,
    kernel_size: int = 5
) -> np.ndarray:

    validate_image(image)

    if not 0 <= low_threshold < high_threshold <= 255:
        raise ValueError(
            "Thresholds must satisfy "
            "0 <= low < high <= 255"
        )

    blurred = preprocess_image(
        image,
        kernel_size=kernel_size
    )

    return cv2.Canny(
        blurred,
        threshold1=low_threshold,
        threshold2=high_threshold,
        apertureSize=3,
        L2gradient=True
    )


# ==========================================
# Hough Transform
# ==========================================

def detect_lines(
    edges: np.ndarray,
    threshold: int = 80,
    min_line_length: int = 100,
    max_line_gap: int = 40
) -> np.ndarray:

    validate_image(edges)

    if edges.ndim != 2:
        raise ValueError(
            "Edge map must be single-channel"
        )

    if threshold <= 0:
        raise ValueError(
            "Threshold must be positive"
        )

    if min_line_length <= 0:
        raise ValueError(
            "Minimum line length must be positive"
        )

    if max_line_gap < 0:
        raise ValueError(
            "Maximum line gap must be non-negative"
        )

    lines = cv2.HoughLinesP(
        edges,
        rho=1,
        theta=np.pi / 180,
        threshold=threshold,
        minLineLength=min_line_length,
        maxLineGap=max_line_gap
    )

    if lines is None:
        return np.empty((0, 4), dtype=np.int32)

    return lines.reshape(-1, 4)


# ==========================================
# Line visualization
# ==========================================

def draw_lines(
    image: np.ndarray,
    lines: np.ndarray,
    color: tuple = (0, 255, 0),
    thickness: int = 3
) -> np.ndarray:

    validate_image(image)

    if image.ndim == 2:
        output = cv2.cvtColor(
            image,
            cv2.COLOR_GRAY2BGR
        )

    elif image.shape[2] == 4:
        output = cv2.cvtColor(
            image,
            cv2.COLOR_BGRA2BGR
        )

    else:
        output = image.copy()

    for x1, y1, x2, y2 in lines:

        cv2.line(
            output,
            (int(x1), int(y1)),
            (int(x2), int(y2)),
            color,
            thickness,
            cv2.LINE_AA
        )

    return output


# ==========================================
# Morphological closing
# ==========================================

def close_edges(
    edges: np.ndarray,
    kernel_size: int = 7,
    iterations: int = 2
) -> np.ndarray:

    validate_image(edges)

    if edges.ndim != 2:
        raise ValueError(
            "Edge map must be single-channel"
        )

    if kernel_size < 3 or kernel_size % 2 == 0:
        raise ValueError(
            "Kernel size must be odd and >= 3"
        )

    if iterations < 1:
        raise ValueError(
            "Iterations must be positive"
        )

    kernel = cv2.getStructuringElement(
        cv2.MORPH_RECT,
        (kernel_size, kernel_size)
    )

    return cv2.morphologyEx(
        edges,
        cv2.MORPH_CLOSE,
        kernel,
        iterations=iterations
    )


# ==========================================
# Combine Canny edges and Hough lines
# ==========================================

def reinforce_edges(
    edges: np.ndarray,
    lines: np.ndarray,
    thickness: int = 2
) -> np.ndarray:

    output = edges.copy()

    for x1, y1, x2, y2 in lines:

        cv2.line(
            output,
            (int(x1), int(y1)),
            (int(x2), int(y2)),
            255,
            thickness
        )

    return output


# ==========================================
# Find the largest valid quadrilateral
# ==========================================

def find_document_contour(
    edges: np.ndarray,
    min_area_ratio: float = 0.05,
    max_area_ratio: float = 0.95
) -> np.ndarray | None:

    validate_image(edges)

    if edges.ndim != 2:
        raise ValueError(
            "Edge map must be single-channel"
        )

    if not 0 < min_area_ratio < max_area_ratio <= 1:
        raise ValueError("Invalid area ratios")

    height, width = edges.shape

    image_area = height * width

    contours, _ = cv2.findContours(
        edges.copy(),
        cv2.RETR_LIST,
        cv2.CHAIN_APPROX_SIMPLE
    )

    contours = sorted(
        contours,
        key=cv2.contourArea,
        reverse=True
    )

    best_quad = None
    best_area = 0.0

    for contour in contours:

        area = cv2.contourArea(contour)

        area_ratio = area / image_area

        if not min_area_ratio <= area_ratio <= max_area_ratio:
            continue

        perimeter = cv2.arcLength(
            contour,
            True
        )

        if perimeter <= 0:
            continue

        for epsilon_ratio in (
            0.01,
            0.02,
            0.03,
            0.04
        ):

            approx = cv2.approxPolyDP(
                contour,
                epsilon_ratio * perimeter,
                True
            )

            if len(approx) != 4:
                continue

            if not cv2.isContourConvex(approx):
                continue

            quad_area = cv2.contourArea(approx)

            quad_ratio = quad_area / image_area

            if not min_area_ratio <= quad_ratio <= max_area_ratio:
                continue

            if quad_area > best_area:

                best_area = quad_area

                best_quad = approx.reshape(
                    4, 2
                ).astype(np.float32)

            break

    return best_quad


# ==========================================
# Configurable document detection pipeline
# ==========================================

def detect_document(
    image: np.ndarray,
    low_threshold: int = 50,
    high_threshold: int = 150,
    kernel_size: int = 5,
    closing_kernel: int = 7,
    closing_iterations: int = 2,
    min_area_ratio: float = 0.05,
    max_area_ratio: float = 0.95
) -> np.ndarray | None:

    validate_image(image)

    edges = detect_edges(
        image,
        low_threshold=low_threshold,
        high_threshold=high_threshold,
        kernel_size=kernel_size
    )

    lines = detect_lines(edges)

    reinforced = reinforce_edges(
        edges,
        lines
    )

    closed = close_edges(
        reinforced,
        kernel_size=closing_kernel,
        iterations=closing_iterations
    )

    corners = find_document_contour(
        closed,
        min_area_ratio=min_area_ratio,
        max_area_ratio=max_area_ratio
    )

    return corners


# ==========================================
# Otsu fallback detection
# ==========================================

def detect_document_otsu(
    image: np.ndarray
) -> tuple[np.ndarray | None, np.ndarray, float]:
    """
    Detect a document using automatic Otsu thresholding.

    Returns:
        corners: Four document corners or None.
        binary: Binary image after morphological closing.
        threshold_value: Automatically selected threshold.
    """

    validate_image(image)

    if image.ndim == 2:

        gray = image.copy()

    elif image.shape[2] == 4:

        gray = cv2.cvtColor(
            image,
            cv2.COLOR_BGRA2GRAY
        )

    else:

        gray = cv2.cvtColor(
            image,
            cv2.COLOR_BGR2GRAY
        )

    blurred = cv2.GaussianBlur(
        gray,
        (5, 5),
        0
    )

    threshold_value, binary = cv2.threshold(
        blurred,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )

    kernel = cv2.getStructuringElement(
        cv2.MORPH_RECT,
        (7, 7)
    )

    binary = cv2.morphologyEx(
        binary,
        cv2.MORPH_CLOSE,
        kernel,
        iterations=2
    )

    corners = find_document_contour(
        binary,
        min_area_ratio=0.05,
        max_area_ratio=0.95
    )

    return corners, binary, threshold_value


# ==========================================
# Robust document detection pipeline
# ==========================================

def detect_document_robust(
    image: np.ndarray
) -> tuple[np.ndarray | None, str]:
    """
    Detect a document using a three-stage pipeline.

    Stage 1:
        Optimized Canny, Hough and morphological closing.

    Stage 2:
        Stronger morphological closing.

    Stage 3:
        Automatic Otsu thresholding.

    Returns:
        corners: Four unordered corners in original image
                 coordinates, or None.
        method: Detection method used.
    """

    validate_image(image)

    # Stage 1: optimized detection

    corners = detect_document(
        image,
        low_threshold=20,
        high_threshold=60,
        kernel_size=5,
        closing_kernel=7,
        closing_iterations=1
    )

    if corners is not None:

        return corners, "primary"

    # Stage 2: stronger morphological closing

    corners = detect_document(
        image,
        low_threshold=20,
        high_threshold=60,
        kernel_size=5,
        closing_kernel=41,
        closing_iterations=2
    )

    if corners is not None:

        return corners, "strong_closing"

    # Stage 3: Otsu thresholding

    corners, _, _ = detect_document_otsu(
        image
    )

    if corners is not None:

        return corners, "otsu"

    return None, "failed"


# ==========================================
# Final public detection interface
# ==========================================

def detect_document_final(
    image: np.ndarray
) -> np.ndarray | None:
    """
    Return the four detected document corners.

    Input:
        Original OpenCV image.

    Output:
        NumPy float32 array with shape (4, 2),
        containing unordered corners in original
        image coordinates.

        Returns None if detection fails.

    This function is intended for integration
    with the perspective correction module.
    """

    corners, _ = detect_document_robust(
        image
    )

    return corners


# ==========================================
# Draw detected document
# ==========================================

def draw_document(
    image: np.ndarray,
    corners: np.ndarray | None
) -> np.ndarray:

    validate_image(image)

    if image.ndim == 2:
        output = cv2.cvtColor(
            image,
            cv2.COLOR_GRAY2BGR
        )

    elif image.shape[2] == 4:
        output = cv2.cvtColor(
            image,
            cv2.COLOR_BGRA2BGR
        )

    else:
        output = image.copy()

    if corners is None:
        return output

    points = np.round(corners).astype(np.int32)

    cv2.polylines(
        output,
        [points.reshape(-1, 1, 2)],
        True,
        (0, 255, 0),
        4
    )

    for x, y in points:

        cv2.circle(
            output,
            (int(x), int(y)),
            9,
            (0, 0, 255),
            -1
        )

    return output
