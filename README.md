
# DocuScan

Intelligent Document Scanner using Computer Vision,
OpenCV, Hough Transform and Perspective Correction.

## Project Overview

DocuScan is a Computer Vision project designed to
automatically detect documents in images and correct
their perspective to produce flattened document scans.

The project uses classical image processing techniques
without requiring deep learning or model training.

## Team Members

| Member | Responsibility |
|---|---|
| Kouchih Douae | Dataset preparation, preprocessing, document detection, optimization and evaluation |
| Sofia Hazime | Perspective correction, image enhancement, application and export |

Institution: EMSI

Program: Artificial Intelligence and Data Science

Academic year: 2026–2027

## Technologies

- Python 3.11
- OpenCV
- NumPy
- Pandas
- Matplotlib
- Scikit-image
- Jupyter Notebook
- Pytest
- Streamlit (planned application)

## Project Architecture

```text
DocuScan/
├── data/
│   ├── raw/
│   ├── processed/
│   ├── annotations/
│   └── samples/
├── notebooks/
│   └── 01_detection.ipynb
├── src/
│   ├── __init__.py
│   ├── dataset_inspection.py
│   ├── extract_dataset.py
│   ├── preprocessing.py
│   └── detection.py
├── tests/
│   ├── test_preprocessing.py
│   └── test_detection.py
├── results/
│   ├── images/
│   └── metrics/
├── docs/
│   └── detection_module.md
├── requirements.txt
├── requirements-lock.txt
├── .gitignore
└── README.md
```

## Installation

Clone the repository:

```bash
git clone https://github.com/Douae48/DocuScan.git
cd DocuScan
```

Create a Python 3.11 virtual environment using uv:

```bash
uv venv --python 3.11 .venv
```

Activate the environment on Windows:

```powershell
.venv\Scripts\activate
```

On Linux or macOS:

```bash
source .venv/bin/activate
```

Install the dependencies:

```bash
uv pip install -r requirements-lock.txt
```

Verify the environment:

```bash
uv pip check
```

## Dataset

SmartDoc Challenge 1 Sample Dataset.

Source:
https://zenodo.org/records/1230218

| Document type | Images | Split |
|---|---:|---|
| Datasheet | 214 | Development |
| Letter | 176 | Development |
| Magazine | 198 | Test |
| Total | 588 | |

The dataset is split by source video to reduce
temporal data leakage.

Raw and processed images are not stored in GitHub.

### Dataset Preparation

Download the sample dataset:

https://zenodo.org/records/1230218/files/sampleDataset.tar.gz?download=1

Place the archive in data/raw/ and extract it:

```bash
tar -xzf data/raw/sampleDataset.tar.gz -C data/raw
```

Inspect the dataset:

```bash
python -m src.dataset_inspection
```

Extract images and annotations:

```bash
python -m src.extract_dataset
```

## Computer Vision Pipeline

```mermaid
flowchart TD
    A[Input Image] --> B[Image Validation]
    B --> C[Grayscale Conversion]
    C --> D[Gaussian Blur]
    D --> E[Canny Edge Detection]
    E --> F[Hough Line Detection]
    F --> G[Edge Reinforcement]
    G --> H[Morphological Closing]
    H --> I[Quadrilateral Detection]
    I --> J{Document detected?}
    J -->|Yes| K[Four Document Corners]
    J -->|No| L[Strong Closing]
    L --> M{Document detected?}
    M -->|Yes| K
    M -->|No| N[Otsu Thresholding]
    N --> O{Document detected?}
    O -->|Yes| K
    O -->|No| P[Detection Failure]
    K --> Q[Perspective Correction - Planned]
    Q --> R[Image Enhancement - Planned]
    R --> S[Final Scanned Document]
```

## Document Detection

The robust detection module uses three consecutive
strategies:

1. Optimized Canny and Hough detection.
2. Strong morphological closing.
3. Automatic Otsu thresholding.

The algorithm returns four document corners in
the original image coordinates.

### Usage

```python
import cv2

from src.detection import (
    detect_document_final,
    draw_document
)

image = cv2.imread("document.jpg")

if image is None:
    raise FileNotFoundError("document.jpg")

corners = detect_document_final(image)

if corners is not None:

    result = draw_document(image, corners)

    cv2.imwrite("detected_document.jpg", result)

    print("Document detected successfully.")

else:

    print("Document not detected.")
```

### Integration Contract

Function:

detect_document_final(image)

Returns:

- NumPy array with shape (4, 2).
- Data type float32.
- Four unordered document corners.
- Original image coordinates.
- None if detection fails.

The perspective correction module must order
the corners before computing the homography.

## Experimental Results

### Algorithm Optimization

| Metric | Baseline | Optimized | Robust |
|---|---:|---:|---:|
| Detection rate | 69.49% | 86.15% | 96.92% |
| Good detection rate | 69.49% | 86.15% | 94.62% |
| Mean IoU | 0.6878 | 0.8485 | 0.9377 |
| Mean processing time | 25.26 ms | 29.01 ms | 34.22 ms |

### Final Test Performance

| Metric | Result | Target |
|---|---:|---:|
| Detection rate | 98.48% | >= 90% |
| Good detection rate | 96.97% | >= 90% |
| Mean IoU | 0.9590 | >= 0.85 |
| Mean corner error | 0.4644% | <= 3% |
| Mean processing time | 37.65 ms | <= 2000 ms |

All five detection targets were achieved on the
selected SmartDoc sample test set.

A good detection is defined as a detection with
an IoU greater than or equal to 0.85.

## Results and Visualizations

Experimental metrics are available in:

[Results and metrics](results/metrics/)

The evaluation notebook generates six visualizations:

- Algorithm configuration comparison.
- Development vs Test comparison.
- Detection result distribution.
- IoU distribution.
- Development detection examples.
- Test detection examples.

## Unit Testing

Run all available tests:

```bash
python -m pytest tests/ -v
```

Latest observed result:

```text
62 passed in 0.58s
```

| Module | Tests passed |
|---|---:|
| Preprocessing | 21/21 |
| Detection | 41/41 |
| Total | 62/62 |

## Documentation

Detailed technical documentation:

[Document Detection Module](docs/detection_module.md)

## Project Status

- [x] Repository initialization
- [x] Python environment configuration
- [x] Dataset preparation
- [x] Exploratory data analysis
- [x] Image preprocessing
- [x] Canny edge detection
- [x] Hough transform
- [x] Quadrilateral detection
- [x] Robust detection optimization
- [x] Development evaluation
- [x] Final test evaluation
- [x] Detection unit testing
- [x] Experimental metrics and visualizations
- [x] Detection module documentation
- [ ] Perspective correction integration
- [ ] Image enhancement integration
- [ ] Streamlit application integration
- [ ] End-to-end evaluation
- [ ] Final academic report

## Limitations

The current evaluation uses 588 frames extracted
from only three source videos.

The test set contains one source video.

Reflections, blur and complex backgrounds may
cause incorrect detections or detection failures.

Generalization to arbitrary real-world documents
has not yet been established.

The reported metrics evaluate document detection,
not the complete document scanning pipeline.

## Authors

- Kouchih Douae
- Sofia Hazime

EMSI — Computer Vision Project — 2026–2027
