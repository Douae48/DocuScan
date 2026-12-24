"""Évaluation de présence, de localisation et de redressement sur photos réelles."""

import hashlib
import json
from time import perf_counter

import cv2
import numpy as np
import pandas as pd

from src.detection import detect_document_final
from src.manual_correction import validate_corners
from src.pipeline import process_document
from src.prepare_evaluation import ROOT, PHOTOS, MANIFEST
from src.transformation import order_points, compute_homography

OUTPUT = ROOT / "results/independent"
IOU_MIN = 0.85
ERROR_MAX = 0.05


def polygon_iou(a, b):
    a, b = order_points(a), order_points(b)
    intersection, _ = cv2.intersectConvexConvex(a, b)
    union = cv2.contourArea(a) + cv2.contourArea(b) - intersection
    return float(np.clip(intersection / union, 0, 1))


def rectification_error(corners, reference, result):
    """Écart maximal des vrais coins aux coins de sortie, en fraction de diagonale."""
    h, w = result.shape[:2]
    target = np.float32([[0, 0], [w-1, 0], [w-1, h-1], [0, h-1]])
    transform = compute_homography(order_points(corners), target)
    projected = cv2.perspectiveTransform(order_points(reference)[None], transform)[0]
    # Accepter un changement de sommet de départ (rotation du papier).
    errors = [np.linalg.norm(projected - np.roll(target, i, axis=0), axis=1).max()
              for i in range(4)]
    return min(errors) / np.hypot(w-1, h-1)


def assess(image, reference, supplied=None):
    start = perf_counter()
    corners = detect_document_final(image) if supplied is None else validate_corners(image, supplied)
    detected_at = perf_counter()
    result, error = None, ""
    if corners is not None:
        try:
            result = process_document(image, corners, "color")
        except (ValueError, cv2.error) as exc:
            error = str(exc)
    end = perf_counter()
    metrics = dict(detected=corners is not None, processed=result is not None,
                   detection_ms=(detected_at-start)*1000 if supplied is None else np.nan,
                   warp_ms=(end-detected_at)*1000 if corners is not None else np.nan,
                   total_ms=(end-start)*1000, error=error, iou=np.nan,
                   max_error=np.nan, success=None)
    if reference is not None:
        metrics["success"] = False
        if corners is not None:
            metrics["iou"] = polygon_iou(corners, reference)
        if result is not None:
            gap = rectification_error(corners, reference, result)
            metrics.update(max_error=gap, success=bool(gap <= ERROR_MAX and metrics["iou"] >= IOU_MIN))
    return metrics


def ratio(a, b):
    return a / b if b else np.nan


def summarize(frame):
    positive = frame[frame.present]
    negative = frame[~frame.present]
    tp, fp = int(positive.detected.sum()), int(negative.detected.sum())
    fn, tn = len(positive)-tp, len(negative)-fp
    return dict(n=len(frame), tp=tp, fp=fp, tn=tn, fn=fn,
                detection_rate=ratio(tp, len(positive)), recall=ratio(tp, tp+fn),
                precision=ratio(tp, tp+fp), f1=ratio(2*tp, 2*tp+fp+fn),
                processed_rate=positive.processed.mean(), success_rate=positive.success.mean(),
                mean_iou_detected=positive.iou.mean(), mean_iou_all=positive.iou.fillna(0).mean(),
                mean_ms=frame.total_ms.mean(), median_ms=frame.total_ms.median(),
                p95_ms=frame.total_ms.quantile(.95))


def evaluate():
    manifest = pd.read_csv(MANIFEST, keep_default_na=False)
    selections = pd.read_csv(MANIFEST.with_name("assisted.csv"), index_col="image")
    rows, pairs = [], []
    for item in manifest.itertuples():
        path = PHOTOS / item.image
        if hashlib.sha256(path.read_bytes()).hexdigest() != item.sha256:
            raise ValueError(f"Photo modifiée : {path}")
        image = cv2.imread(str(path))
        reference = np.float32(json.loads(item.corners)) if item.doc else None
        h, w = image.shape[:2]
        auto = assess(image, reference)
        rows.append(dict(image=item.image, category=item.category, level=item.level,
                         present=bool(item.doc), **auto))
        if reference is None:
            continue
        # Les annotations humaines permettent de tester la transformation seule.
        # Elles ne sont jamais notées contre elles-mêmes.
        for method, points in [("annotation_humaine", reference), ("automatique", None),
                               ("selection_assistee", selections.loc[item.image].to_numpy()
                                if item.image in selections.index else None)]:
            if method == "automatique":
                scores = auto
            elif method == "annotation_humaine":
                bounded = np.clip(points, 0, [w-1, h-1])
                scores = assess(image, None, bounded)
                scores["clipped"] = bool(np.any(bounded != points))
            elif points is not None:
                scale = min(248/w, 255/h)
                corners = points.reshape(4, 2) * [(w-1)/(round(w*scale)-1), (h-1)/(round(h*scale)-1)]
                scores = assess(image, reference, corners)
            else:
                continue
            pairs.append(dict(image=item.image, level=item.level, method=method, **scores))
    return pd.DataFrame(rows), pd.DataFrame(pairs)


def run():
    frame, pairs = evaluate()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    groups = {"total": frame, **dict(list(frame.groupby("level")))}
    groups.update(dict(list(frame[frame.present].groupby("category"))))
    summary = pd.DataFrame({name: summarize(group) for name, group in groups.items()}).T
    total = summary.loc["total"]
    matrix = pd.DataFrame([[total.tn, total.fp], [total.fn, total.tp]],
                          index=["absent", "présent"], columns=["absent", "présent"], dtype=int)
    frame.to_csv(OUTPUT/"images.csv", index=False)
    pairs.to_csv(OUTPUT/"comparison.csv", index=False)
    matrix.to_csv(OUTPUT/"confusion.csv", index_label="réel / prédit")
    summary.to_csv(OUTPUT/"metrics.csv", index_label="groupe")
    return summary, matrix, pairs


if __name__ == "__main__":
    print(run()[0].round(3).to_string())
