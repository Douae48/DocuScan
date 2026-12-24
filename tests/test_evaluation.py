import numpy as np
import pandas as pd
import pytest

from src.evaluation import assess, polygon_iou, summarize

SQUARE = np.float32([[0, 0], [100, 0], [100, 100], [0, 100]])


def test_iou_geometry():
    assert polygon_iou(SQUARE, SQUARE[::-1]) == pytest.approx(1)
    assert polygon_iou(SQUARE, SQUARE + [50, 0]) == pytest.approx(1/3)
    assert polygon_iou(SQUARE, SQUARE + 200) == 0


def test_warp_can_complete_without_correct_geometry():
    image = np.zeros((160, 160, 3), np.uint8)
    good = assess(image, SQUARE, SQUARE)
    assert good["success"] and good["max_error"] < 1e-5
    bad = assess(image, SQUARE, SQUARE + [25, 0])
    assert bad["processed"] and not bad["success"]


def test_confusion_and_missing_detection():
    frame = pd.DataFrame(dict(present=[True, True, True, False, False],
                              detected=[True, False, False, True, False],
                              processed=[True, False, False, True, False],
                              success=[True, False, False, None, None],
                              iou=[.9, None, None, None, None], total_ms=[1, 2, 3, 4, 5]))
    result = summarize(frame)
    assert [result[k] for k in ("tp", "fp", "tn", "fn")] == [1, 1, 1, 2]
    assert result["precision"] == .5
    assert result["recall"] == pytest.approx(1/3)
    assert result["f1"] == pytest.approx(.4)
    assert result["mean_iou_all"] == pytest.approx(.3)
    assert result["mean_iou_detected"] == .9
    assert np.isnan(summarize(frame[~frame.present])["success_rate"])


def test_negative_image_is_not_a_failed_rectification():
    result = assess(np.zeros((80, 100, 3), np.uint8), None)
    assert not result["detected"]
    assert result["success"] is None
