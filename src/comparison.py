"""Comparaison d’une correction avec le détecteur sur la même photo."""

import csv
import json
from io import StringIO

import cv2
import numpy as np

from src.detection import detect_document_final
from src.evaluation import ERROR_MAX, IOU_MIN, polygon_iou, rectification_error
from src.pipeline import process_document
from src.prepare_evaluation import MANIFEST
from src.transformation import order_points


def annotation_for(digest):
    """Identifier les octets d'origine, même si la photo a été renommée."""
    if MANIFEST.exists():
        with MANIFEST.open(encoding="utf-8") as file:
            for row in csv.DictReader(file):
                if row["sha256"] == digest:
                    return row["image"], json.loads(row["corners"]) if row["corners"] else None
    return None, None


def automatic_scan(image, mode):
    """Calculer le témoin à la demande, indépendamment des points manuels."""
    try:
        points = detect_document_final(image)
        if points is None:
            return None, None
        return points, process_document(image, points, mode)
    except (ValueError, cv2.error):
        return None, None


def measurements(image, points, scan, reference):
    """Une mesure indisponible reste vide, y compris quand le détecteur échoue."""
    values = dict(area_pct=None, iou=None, max_error_pct=None, success=None)
    if points is None:
        if reference is not None:
            values["success"] = False
        return values
    height, width = image.shape[:2]
    area = cv2.contourArea(order_points(points))
    values["area_pct"] = 100 * area / ((width - 1) * (height - 1))
    if reference is not None:
        iou = polygon_iou(points, reference)
        error = rectification_error(points, reference, scan)
        values.update(iou=iou, max_error_pct=100 * error,
                      success=bool(iou >= IOU_MIN and error <= ERROR_MAX))
    return values


def compare(image, saved, mode):
    """Mémoriser seulement le dernier témoin dans la session de cette photo."""
    if saved.get("baseline_mode") != mode:
        saved["baseline"] = automatic_scan(image, mode)
        saved["baseline_mode"] = mode
    auto_points, auto_scan = saved["baseline"]
    name, reference = annotation_for(saved["key"])
    manual = saved["corners"]
    auto = measurements(image, auto_points, auto_scan, reference)
    edited = measurements(image, manual, saved["results"][mode], reference)
    delta = None if auto["iou"] is None else edited["iou"] - auto["iou"]
    row = dict(sha256=saved["key"], image=name, mode=mode,
               manual_seconds=saved["seconds"], auto_available=auto_scan is not None,
               auto_points=json.dumps(np.asarray(auto_points).tolist()) if auto_scan is not None else None,
               manual_points=json.dumps(np.asarray(manual).tolist()),
               overlap_iou=polygon_iou(auto_points, manual) if auto_scan is not None else None,
               delta_iou=delta)
    for method, metrics in [("auto", auto), ("manual", edited)]:
        row.update({f"{method}_{key}": value for key, value in metrics.items()})
    return auto_scan, row


def csv_record(row):
    output = StringIO()
    writer = csv.DictWriter(output, fieldnames=row.keys())
    writer.writeheader()
    writer.writerow(row)
    return output.getvalue().encode("utf-8-sig")
