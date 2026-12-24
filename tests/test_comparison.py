import csv
from io import StringIO

import numpy as np
import pytest

from src import comparison
from src.pipeline import process_document


@pytest.fixture
def example():
    image = np.zeros((101, 201, 3), np.uint8)
    points = np.float32([[0, 0], [100, 0], [100, 100], [0, 100]])
    scan = process_document(image, points)
    saved = dict(key="unknown", corners=points, seconds=5.25, results={"color": scan})
    return image, saved


def test_reference_by_digest_only():
    with comparison.MANIFEST.open() as file:
        rows = list(csv.DictReader(file))
    name, corners = comparison.annotation_for(rows[0]["sha256"])
    assert name == rows[0]["image"] and len(corners) == 4
    assert comparison.annotation_for(rows[0]["image"]) == (None, None)
    assert comparison.annotation_for(rows[-1]["sha256"]) == (rows[-1]["image"], None)


def test_unannotated_photo_has_overlap_without_quality_score(example, monkeypatch):
    image, saved = example
    monkeypatch.setattr(comparison, "detect_document_final", lambda img: saved["corners"] + [50, 0])
    _, row = comparison.compare(image, saved, "color")
    assert row["overlap_iou"] == pytest.approx(1/3)
    assert row["manual_area_pct"] == 50
    assert row["delta_iou"] is row["manual_success"] is row["auto_iou"] is None
    exported = next(csv.DictReader(StringIO(comparison.csv_record(row).decode("utf-8-sig"))))
    assert exported["manual_seconds"] == "5.25"
    assert exported["delta_iou"] == ""


@pytest.mark.parametrize("shift", [None, 0, 50])
def test_annotated_comparison_and_missing_detection(example, monkeypatch, shift):
    image, saved = example
    truth = saved["corners"]
    monkeypatch.setattr(comparison, "annotation_for", lambda key: ("test.jpg", truth))
    monkeypatch.setattr(comparison, "detect_document_final",
                        lambda img: None if shift is None else truth + [shift, 0])
    _, row = comparison.compare(image, saved, "color")
    assert row["manual_success"] and row["manual_iou"] == 1
    assert row["auto_success"] == (shift == 0)
    if shift is None:
        assert row["delta_iou"] is row["overlap_iou"] is None
    else:
        assert row["delta_iou"] == pytest.approx(0 if shift == 0 else 2/3)
