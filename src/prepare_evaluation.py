"""Construire le corpus local sans modifier les données de développement."""

import hashlib
import json
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

import cv2
import pandas as pd
from skimage import data

ROOT = Path(__file__).resolve().parents[1]
PHOTOS = ROOT / "data/evaluation"
MANIFEST = ROOT / "data/annotations/independent.csv"
REVISION = "7144ca19d790b8778bfbf90e53bf2e9111ffeaa5"
BASE = f"https://huggingface.co/datasets/Prj2-DocScanner/DocScanner/resolve/{REVISION}/test/"
NEGATIVES = ("astronaut.png", "camera.png", "coffee.png", "chelsea.png",
             "grass.png", "brick.png", "gravel.png", "rocket.jpg", "hubble_deep_field.jpg")


def download(url):
    for attempt in range(3):
        try:
            with urlopen(url, timeout=40) as response:
                return response.read()
        except OSError:
            if attempt == 2:
                raise


def fetch(row):
    path = PHOTOS / row["image"]
    if not path.exists():
        if row["doc"]:
            path.write_bytes(download(row["source"]))
        else:
            shutil.copyfile(Path(data.data_dir) / row["source"], path)
    image = cv2.imread(str(path))
    expected = row.pop("shape", None)
    if image is None or (expected and image.shape[:2] != expected):
        raise ValueError(f"Image illisible ou taille inattendue : {path}")
    row["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    return row


def prepare():
    PHOTOS.mkdir(parents=True, exist_ok=True)
    rows = []
    for line in download(BASE + "metadata.jsonl").splitlines():
        item = json.loads(line)
        if item["source"] != "manual" or item["quality"] != "ok":
            raise ValueError(item["file_name"])
        rows.append(dict(image=Path(item["file_name"]).name, doc=item["doc"],
                         shape=(item["height"], item["width"]), category=item["category"], level=item["level"],
                         corners=json.dumps(item["corners"]), source=BASE + item["file_name"]))
    for name in NEGATIVES:
        rows.append(dict(image="sans_document_" + name, doc="", category="negative",
                         level="negative", corners="", source=name))
    with ThreadPoolExecutor(max_workers=4) as pool:
        frame = pd.DataFrame(pool.map(fetch, rows))
    if len(frame) != 57 or frame.sha256.nunique() != 57:
        raise ValueError("Corpus incomplet ou doublons")
    if MANIFEST.exists():
        pd.testing.assert_frame_equal(pd.read_csv(MANIFEST, keep_default_na=False), frame)
    else:
        frame.to_csv(MANIFEST, index=False)
    print(frame.groupby(["category", "level"]).size())


if __name__ == "__main__":
    prepare()
