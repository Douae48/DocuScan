from pathlib import Path
import xml.etree.ElementTree as ET

import cv2
import pandas as pd


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_DIR = PROJECT_ROOT / "data" / "raw" / "sampleDataset"

VIDEO_DIR = DATASET_DIR / "input_sample" / "background00"

GT_DIR = (
    DATASET_DIR
    / "input_sample_groundtruth"
    / "background00_gt"
)


def inspect_dataset():
    """
    Inspect SmartDoc videos and their ground truth annotations.
    """

    results = []

    video_files = sorted(VIDEO_DIR.glob("*.avi"))

    if not video_files:
        raise FileNotFoundError(
            f"No AVI videos found in {VIDEO_DIR}"
        )

    for video_path in video_files:

        document_name = video_path.stem

        xml_path = GT_DIR / f"{document_name}.gt.xml"

        if not xml_path.exists():
            raise FileNotFoundError(
                f"Missing annotation: {xml_path}"
            )

        # Read video metadata
        cap = cv2.VideoCapture(str(video_path))

        if not cap.isOpened():
            cap.release()
            raise RuntimeError(
                f"Cannot open video: {video_path}"
            )

        try:
            width = int(
                cap.get(cv2.CAP_PROP_FRAME_WIDTH)
            )

            height = int(
                cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
            )

            fps = cap.get(cv2.CAP_PROP_FPS)

            frame_count = int(
                cap.get(cv2.CAP_PROP_FRAME_COUNT)
            )

            duration = frame_count / fps if fps > 0 else 0

        finally:
            cap.release()

        # Read XML annotations
        tree = ET.parse(xml_path)
        root = tree.getroot()

        frames = root.findall(
            "./segmentation_results/frame"
        )

        valid_frames = [
            frame for frame in frames
            if frame.get("rejected") == "false"
        ]

        rejected_frames = [
            frame for frame in frames
            if frame.get("rejected") == "true"
        ]

        annotation_count = len(frames)

        frame_indices = [
            int(frame.attrib["index"])
            for frame in frames
        ]

        expected_indices = list(
            range(1, frame_count + 1)
        )

        indices_match = frame_indices == expected_indices

        invalid_annotations = sum(
            sorted(
                point.get("name", "")
                for point in frame.findall("point")
            ) != ["bl", "br", "tl", "tr"]
            for frame in valid_frames
        )

        # Store results
        results.append({
            "document": document_name,
            "width": width,
            "height": height,
            "fps": round(fps, 2),
            "video_frames": frame_count,
            "duration_sec": round(duration, 2),
            "xml_annotations": annotation_count,
            "valid_frames": len(valid_frames),
            "rejected_frames": len(rejected_frames),
            "invalid_annotations": invalid_annotations,
            "count_match": frame_count == annotation_count,
            "indices_match": indices_match
        })

    return pd.DataFrame(results)


def main():

    print("=" * 70)
    print("DOCUSCAN - SMARTDOC DATASET INSPECTION")
    print("=" * 70)

    df = inspect_dataset()

    print("\nVIDEO AND ANNOTATION INFORMATION\n")

    print(df.to_string(index=False))

    print("\n" + "=" * 70)
    print("DATASET SUMMARY")
    print("=" * 70)

    print(f"Total videos: {len(df)}")

    print(
        f"Total video frames: "
        f"{df['video_frames'].sum()}"
    )

    print(
        f"Total XML annotations: "
        f"{df['xml_annotations'].sum()}"
    )

    print(
        f"Total valid frames: "
        f"{df['valid_frames'].sum()}"
    )

    print(
        f"Total rejected frames: "
        f"{df['rejected_frames'].sum()}"
    )

    print(
        f"Invalid corner annotations: "
        f"{df['invalid_annotations'].sum()}"
    )

    print(
        f"All frame counts match: "
        f"{df['count_match'].all()}"
    )

    print(
        f"All frame indices match: "
        f"{df['indices_match'].all()}"
    )


if __name__ == "__main__":
    main()