from pathlib import Path
import xml.etree.ElementTree as ET

import cv2
import numpy as np
import pandas as pd


# ==========================================
# Project paths
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_DIR = PROJECT_ROOT / "data/raw/sampleDataset"

VIDEO_DIR = DATASET_DIR / "input_sample/background00"

GT_DIR = (
    DATASET_DIR
    / "input_sample_groundtruth/background00_gt"
)

IMAGE_DIR = PROJECT_ROOT / "data/processed/images"

ANNOTATION_DIR = PROJECT_ROOT / "data/annotations"

CSV_PATH = ANNOTATION_DIR / "annotations.csv"

CORNER_ORDER = ("tl", "tr", "br", "bl")


# ==========================================
# Read XML annotations
# ==========================================

def load_annotations(xml_path):

    root = ET.parse(xml_path).getroot()

    annotations = {}

    for frame in root.findall(
        "./segmentation_results/frame"
    ):

        frame_index = int(frame.attrib["index"])

        if frame_index in annotations:
            raise ValueError(
                f"Duplicate frame index: {frame_index}"
            )

        if frame.get("rejected") == "true":
            annotations[frame_index] = None
            continue

        if frame.get("rejected") != "false":
            raise ValueError(
                f"Invalid rejected attribute: {frame_index}"
            )

        points = {}

        for point in frame.findall("point"):

            name = point.attrib["name"]

            if name in points:
                raise ValueError(
                    f"Duplicate corner: {name}"
                )

            points[name] = (
                float(point.attrib["x"]),
                float(point.attrib["y"])
            )

        if set(points) != set(CORNER_ORDER):
            raise ValueError(
                f"Invalid corners in frame {frame_index}"
            )

        annotations[frame_index] = points

    return annotations


# ==========================================
# Validate corner coordinates
# ==========================================

def validate_corners(points, width, height):

    corners = np.array(
        [points[name] for name in CORNER_ORDER],
        dtype=np.float32
    )

    if not np.isfinite(corners).all():
        return False

    if np.any(corners[:, 0] < 0):
        return False

    if np.any(corners[:, 0] >= width):
        return False

    if np.any(corners[:, 1] < 0):
        return False

    if np.any(corners[:, 1] >= height):
        return False

    if not cv2.isContourConvex(
        corners.reshape(-1, 1, 2)
    ):
        return False

    if cv2.contourArea(corners) <= 0:
        return False

    return True


# ==========================================
# Extract video frames
# ==========================================

def extract_video(video_path):

    document_name = video_path.stem

    document_type = document_name.rstrip("0123456789")

    xml_path = GT_DIR / f"{document_name}.gt.xml"

    annotations = load_annotations(xml_path)

    output_dir = IMAGE_DIR / document_name

    output_dir.mkdir(parents=True, exist_ok=True)

    cap = cv2.VideoCapture(str(video_path))

    if not cap.isOpened():
        cap.release()

        raise RuntimeError(
            f"Cannot open video: {video_path}"
        )

    records = []

    frame_index = 0
    rejected_count = 0
    invalid_count = 0

    try:

        while True:

            success, image = cap.read()

            if not success:
                break

            frame_index += 1

            if frame_index not in annotations:
                raise ValueError(
                    f"Missing annotation: "
                    f"{document_name}, frame {frame_index}"
                )

            points = annotations[frame_index]

            if points is None:
                rejected_count += 1
                continue

            height, width = image.shape[:2]

            if not validate_corners(
                points, width, height
            ):
                invalid_count += 1
                continue

            image_name = (
                f"{document_name}_{frame_index:04d}.jpg"
            )

            image_path = output_dir / image_name

            saved = cv2.imwrite(
                str(image_path),
                image,
                [cv2.IMWRITE_JPEG_QUALITY, 95]
            )

            if not saved:
                raise RuntimeError(
                    f"Cannot save image: {image_path}"
                )

            record = {
                "image_name": image_name,
                "image_path": image_path.relative_to(
                    PROJECT_ROOT
                ).as_posix(),
                "document": document_name,
                "document_type": document_type,
                "frame_index": frame_index,
                "width": width,
                "height": height
            }

            for corner in CORNER_ORDER:

                x, y = points[corner]

                record[f"{corner}_x"] = x
                record[f"{corner}_y"] = y

            records.append(record)

    finally:

        cap.release()

    if set(annotations) != set(
        range(1, frame_index + 1)
    ):
        raise ValueError(
            f"Frame/annotation mismatch: {document_name}"
        )

    print(f"\nDocument: {document_name}")
    print(f"Decoded frames: {frame_index}")
    print(f"Extracted images: {len(records)}")
    print(f"Rejected frames: {rejected_count}")
    print(f"Invalid corners: {invalid_count}")

    return records


# ==========================================
# Main
# ==========================================

def main():

    print("=" * 70)
    print("DOCUSCAN - SMARTDOC DATASET EXTRACTION")
    print("=" * 70)

    IMAGE_DIR.mkdir(parents=True, exist_ok=True)

    ANNOTATION_DIR.mkdir(parents=True, exist_ok=True)

    video_files = sorted(VIDEO_DIR.glob("*.avi"))

    if not video_files:
        raise FileNotFoundError(
            f"No videos found in {VIDEO_DIR}"
        )

    all_records = []

    for video_path in video_files:

        records = extract_video(video_path)

        all_records.extend(records)

    if not all_records:
        raise RuntimeError("No valid images extracted")

    df = pd.DataFrame(all_records)

    df.to_csv(CSV_PATH, index=False)

    print("\n" + "=" * 70)
    print("EXTRACTION SUMMARY")
    print("=" * 70)

    print(f"Total videos: {len(video_files)}")
    print(f"Total extracted images: {len(df)}")
    print(f"Total CSV annotations: {len(df)}")

    print("\nImages per document type:")

    print(
        df["document_type"]
        .value_counts()
        .to_string()
    )

    print(f"\nImages directory: {IMAGE_DIR}")
    print(f"Annotations file: {CSV_PATH}")

    print("\nFirst 5 annotations:")

    print(df.head().to_string(index=False))

    print("\nExtraction completed successfully.")


if __name__ == "__main__":
    main()