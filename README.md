
# DocuScan

Intelligent Document Scanner using Computer Vision,
OpenCV, Hough Transform and Perspective Correction.

## Project Overview

DocuScan is a Computer Vision project designed to
automatically detect documents in images and correct
their perspective to produce flattened document scans.
The Streamlit app also supports camera input, interactive corner adjustment,
three rendering modes and PNG, JPEG or single-page PDF export.

The project uses classical image processing techniques
without requiring deep learning or model training.

## Team Members

| Member | Responsibility |
|---|---|
| Kouchih Douae | SmartDoc preparation, preprocessing, Canny and Hough detection, optimization and detector evaluation |
| Sofia Hazime | Homography, image enhancement, processing pipeline, Streamlit interface, export and initial evaluation notebook |
| Adam Biloul | Interactive corner correction, independent experimental evaluation, integration tests and final validation |

Institution: EMSI

Program: Computer Engineering, AI and Big Data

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
- Streamlit and JavaScript for interactive editing

## Project Architecture

```text
DocuScan/
├── app.py
├── data/                 # annotations, samples and local datasets
├── notebooks/            # detection, correction, integration and evaluation
├── src/
│   ├── dataset_inspection.py, extract_dataset.py
│   ├── preprocessing.py, detection.py
│   ├── transformation.py, enhancement.py, pipeline.py
│   ├── manual_correction.py, corner_editor.py, corner_editor.js, live_preview.js
│   ├── comparison.py, comparison_view.py
│   ├── export.py
│   └── prepare_evaluation.py, evaluation.py, evaluation_plots.py
├── tests/
├── results/              # SmartDoc metrics and independent evaluation
├── docs/
├── requirements.txt
└── requirements-lock.txt
```

## Installation

Clone the repository:

```bash
git clone https://github.com/Douae48/DocuScan.git
cd DocuScan
```

Use the branch containing the interactive editor. For a local checkout with
this branch already present, run `git switch feature/evaluation-manual-correction`.
A fresh clone only has access to branches published on GitHub.

Create a Python 3.11 virtual environment with the standard library on macOS or Linux:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-lock.txt
python -m pip check
```

Alternatively, use uv:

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

## Run the scanner

```bash
python -m streamlit run app.py --server.address=127.0.0.1
```

Open [the local app](http://127.0.0.1:8501) and select **Scanner**.
Try [the sample photo](data/samples/document_sofia.jpg) and select
**Numériser le document**. Use **Ajuster les coins** to refine the outline.
The editor opens automatically if detection fails. **Appliquer** confirms
the preview. A 3× magnifier and a live perspective preview help place the corners.
After validation, **Auto / Manuel** compares both scans and offers a CSV
download. Reference-based scores are available for recognized annotated photos.
The scanner runs without downloading either research dataset.

## SmartDoc dataset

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
    O -->|No| P[Manual corner editor]
    A -->|Manual mode| P
    K -->|Adjust| P
    P -->|Validate| Q[Perspective correction]
    K -->|Automatic| Q
    Q --> R[Image enhancement]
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

## SmartDoc detection results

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

The detection notebook generates six visualizations:

- Algorithm configuration comparison.
- Development vs Test comparison.
- Detection result distribution.
- IoU distribution.
- Development detection examples.
- Test detection examples.

## Independent evaluation

[Section 18 of the evaluation notebook](notebooks/04_evaluation.ipynb)
reads the archived results. To reproduce the experiments from the repository root:

```bash
python -m src.prepare_evaluation
python -m src.evaluation
python -m src.evaluation_plots
```

The sample includes 48 photos of 12 documents and 9 negative controls.
[Sources and licensing](docs/evaluation.md) include the non-commercial
CC BY-NC 4.0 terms for DocScanner photos and annotations.

| Metric | Archived run |
|---|---:|
| True positives / false negatives | 46 / 2 |
| True negatives / false positives | 7 / 2 |
| Precision, recall and F1 | 95.83% each |
| Mean IoU on detected positives | 0.7387 |
| Mean IoU across all positives, misses scored zero | 0.7079 |
| Geometric rectification success | 18/48 (37.50%) |
| Mean processing time across 57 photos | 28.93 ms |

The geometric criterion requires IoU ≥ 0.85 and maximum corner reprojection
error ≤ 5% of the output diagonal. A returned outline alone counts as a
presence prediction. The two measures answer different questions.

[CSV results](results/independent/) · [Confusion matrix](results/independent/detection.png)
· [Paired S4 comparison](results/independent/comparison.png)

## Tests

Run all available tests:

```bash
python -m pytest tests/ -v
```

The macOS validation run passed 132 tests. The original 62 preprocessing
and detection tests and 26 correction, enhancement and pipeline tests are
included. The remaining 44 cover corner selection, evaluation, exports and
the Streamlit workflow.

## Documentation

- [User guide](docs/user_guide.md)
- [Document detection](docs/detection_module.md)
- [Perspective correction and enhancement](docs/correction_module.md)
- [Interactive editing and final validation](docs/manual_correction.md)
- [Experimental protocol](docs/evaluation.md)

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
- [x] Perspective correction integration
- [x] Image enhancement integration
- [x] Streamlit application integration
- [x] Interactive manual correction
- [x] Independent pipeline evaluation
- [ ] Final academic report

## Limitations

The SmartDoc detection study uses 588 frames extracted
from only three source videos.

The test set contains one source video.

Reflections, blur and complex backgrounds may
cause incorrect detections or detection failures.

Generalization to arbitrary real-world documents
has not yet been established.

The independent study has repeated views of the same sheets and only nine
negative controls. Replaying annotated points and testing AI-assisted point
selection do not measure human editing time. PDF output contains an image
without OCR. Physical camera and phone behavior still need device testing.

## Authors

- Kouchih Douae
- Sofia Hazime
- Adam Biloul

EMSI — Computer Vision Project — 2026–2027
