"""
Tests du pipeline de traitement DocuScan.
Auteur : Sofia Hazime
"""

import numpy as np
import pytest

from src.pipeline import (
    process_document,
    scan_document
)


@pytest.fixture
def sample_document():

    image = np.full(
        (300, 400, 3), 200, dtype=np.uint8
    )

    corners = np.array([
        [50, 50],
        [250, 50],
        [250, 200],
        [50, 200]
    ], dtype=np.float32)

    return image, corners


def test_color_mode(sample_document):

    image, corners = sample_document

    result = process_document(
        image, corners, mode="color"
    )

    assert result.ndim == 3
    assert result.shape[2] == 3


def test_grayscale_mode(sample_document):

    image, corners = sample_document

    result = process_document(
        image, corners, mode="grayscale"
    )

    assert result.ndim == 2


def test_binary_mode(sample_document):

    image, corners = sample_document

    result = process_document(
        image, corners, mode="binary"
    )

    assert result.ndim == 2

    assert np.all(
        np.isin(np.unique(result), [0, 255])
    )


def test_invalid_mode(sample_document):

    image, corners = sample_document

    with pytest.raises(ValueError):
        process_document(
            image, corners, mode="invalid"
        )


def test_output_dimensions(sample_document):

    image, corners = sample_document

    color = process_document(
        image, corners, "color"
    )

    gray = process_document(
        image, corners, "grayscale"
    )

    binary = process_document(
        image, corners, "binary"
    )

    assert color.shape[:2] == gray.shape
    assert gray.shape == binary.shape


def test_scan_document_invalid_image():

    with pytest.raises(ValueError):
        scan_document(None)


def test_scan_document_no_detection(
    sample_document, monkeypatch
):

    image, _ = sample_document

    monkeypatch.setattr(
        "src.detection.detect_document_final",
        lambda image: None
    )

    with pytest.raises(ValueError):
        scan_document(image)


def test_scan_document_success(
    sample_document, monkeypatch
):

    image, corners = sample_document

    monkeypatch.setattr(
        "src.detection.detect_document_final",
        lambda image: corners
    )

    result = scan_document(
        image, mode="color"
    )

    assert result.shape == (150, 200, 3)