
# DocuScan — Document Detection Module

## 1. Project Information

- Project: DocuScan
- Module: Computer Vision
- Institution: EMSI
- Program: Artificial Intelligence and Data Science
- Academic year: 2026–2027
- Team members: Kouchih Douae and Sofia Hazime
- Detection module author: Kouchih Douae
- Date: November 30, 2026

## 2. Objective

The objective of this module is to automatically detect
a document in an input image and extract its four corners.

The detected corners are subsequently used by the
perspective correction module to generate a flattened
document image.

The solution relies on classical computer vision
techniques without requiring machine learning or
deep learning training.

## 3. Dataset

The dataset is the SmartDoc Challenge 1 Sample Dataset.

Source:
https://zenodo.org/records/1230218

The dataset contains three document videos with
ground-truth corner annotations.

| Document | Frames | Dataset split |
|---|---:|---|
| Datasheet | 214 | Development |
| Letter | 176 | Development |
| Magazine | 198 | Test |
| Total | 588 | |

All images have a resolution of 1920 x 1080 pixels.

The dataset was split by source video rather than
randomly by frame to reduce temporal data leakage.

- Development set: 390 images (66.33%)
- Test set: 198 images (33.67%)
- Overlapping images: 0

The development set was used for algorithm optimization.
The test set was used for final evaluation.

## 4. Data Preparation

The preparation pipeline includes:

1. Downloading the SmartDoc sample dataset.
2. Inspecting the source videos.
3. Parsing XML ground-truth annotations.
4. Extracting video frames as JPEG images.
5. Generating structured CSV annotations.
6. Checking missing values and duplicate images.
7. Splitting the dataset by source video.

### Generated annotation files

- data/annotations/annotations.csv
- data/annotations/development.csv
- data/annotations/test.csv

Raw and processed datasets are excluded from Git
to avoid storing large data files in the repository.

## 5. Image Preprocessing

The preprocessing module is implemented in:

src/preprocessing.py

It provides the following functions:

- validate_image()
- convert_to_grayscale()
- apply_gaussian_blur()
- preprocess_image()

The preprocessing pipeline validates the input image,
converts it to grayscale and applies Gaussian smoothing.

Gaussian kernel: 5 x 5.

The original input image is preserved.

## 6. Detection Algorithm

The detection algorithm is implemented in:

src/detection.py

### 6.1 Canny Edge Detection

Canny edge detection extracts document boundaries
from the preprocessed grayscale image.

Optimized thresholds:

- Low threshold: 20
- High threshold: 60
- Aperture size: 3
- L2 gradient: enabled

### 6.2 Probabilistic Hough Transform

The probabilistic Hough transform detects straight
line segments corresponding to potential document edges.

Parameters:

- Rho: 1 pixel
- Theta: pi / 180
- Threshold: 80
- Minimum line length: 100 pixels
- Maximum line gap: 40 pixels

Detected line segments reinforce the Canny edge map.

### 6.3 Morphological Closing

Morphological closing connects fragmented edges
and helps reconstruct document boundaries.

Primary configuration:

- Rectangular kernel: 7 x 7
- Iterations: 1

Strong closing configuration:

- Rectangular kernel: 41 x 41
- Iterations: 2

### 6.4 Quadrilateral Detection

Contours are extracted using OpenCV findContours.

Polygon approximation is performed using approxPolyDP.

The algorithm selects the largest valid convex
quadrilateral satisfying the following constraints:

- Exactly four vertices.
- Convex polygon.
- Minimum area ratio: 0.05.
- Maximum area ratio: 0.95.

Polygon approximation epsilon ratios:

- 0.01
- 0.02
- 0.03
- 0.04

### 6.5 Robust Detection Strategy

The final algorithm uses three consecutive stages.

Stage 1 — Primary:

- Gaussian smoothing.
- Optimized Canny edge detection.
- Hough line detection.
- Edge reinforcement.
- Standard morphological closing.
- Quadrilateral extraction.

Stage 2 — Strong closing:

- Executed if the primary method returns no corners.
- Uses stronger morphological closing.

Stage 3 — Otsu:

- Executed if the previous methods return no corners.
- Automatic Otsu thresholding.
- Morphological closing with a 7 x 7 kernel.
- Two closing iterations.
- Quadrilateral extraction.

If all three stages fail, the algorithm returns None.

The first stage returning a valid quadrilateral
is accepted. No ground-truth information is used
during detection.

## 7. Public Integration Interface

The public detection function is:

```python
from src.detection import detect_document_final

corners = detect_document_final(image)
```

Input:

- Original OpenCV image.
- NumPy array with uint8 data type.
- Grayscale, BGR or BGRA image.

Output:

- NumPy array with shape (4, 2).
- Data type: float32.
- Coordinates in the original image.
- Corners are not guaranteed to follow a specific order.
- None if detection fails.

The perspective correction module must order the
corners before computing the homography matrix.

Example:

```python
import cv2

from src.detection import detect_document_final

image = cv2.imread("document.jpg")

if image is None:
    raise FileNotFoundError("document.jpg")

corners = detect_document_final(image)

if corners is not None:
    print("Detected corners:")
    print(corners)
else:
    print("Document not detected.")
```

### Diagnostic interface

```python
from src.detection import detect_document_robust

corners, method = detect_document_robust(image)
```

Possible methods:

- primary
- strong_closing
- otsu
- failed

## 8. Evaluation Methodology

The detection module was evaluated using:

- Detection rate.
- Good detection rate.
- Intersection over Union (IoU).
- Normalized corner localization error.
- Processing time.

A detection is considered correct when its
IoU is greater than or equal to 0.85.

Failed detections receive an IoU of zero.

The detection rate measures whether a quadrilateral
was returned, whereas the good detection rate measures
whether the returned quadrilateral satisfies the
IoU quality threshold.

## 9. Development Results

Three algorithm configurations were evaluated.

| Metric | Baseline | Optimized | Robust |
|---|---:|---:|---:|
| Total images | 390 | 390 | 390 |
| Detected images | 271 | 336 | 378 |
| Good detections | 271 | 336 | 369 |
| Detection rate | 69.49% | 86.15% | 96.92% |
| Good detection rate | 69.49% | 86.15% | 94.62% |
| Mean IoU | 0.6878 | 0.8485 | 0.9377 |
| Mean processing time | 25.26 ms | 29.01 ms | 34.22 ms |

The robust configuration improved the detection rate
by approximately 27.43 percentage points compared
with the baseline configuration.

## 10. Final Test Results

| Metric | Result | Target | Status |
|---|---:|---:|---|
| Detection rate | 98.48% | >= 90% | Achieved |
| Good detection rate | 96.97% | >= 90% | Achieved |
| Mean IoU | 0.9590 | >= 0.85 | Achieved |
| Mean corner error | 0.4644% | <= 3% | Achieved |
| Mean processing time | 37.65 ms | <= 2000 ms | Achieved |

Additional results:

- Total test images: 198
- Detected images: 195
- Correct detections: 192
- Incorrect detections: 3
- Failed detections: 3
- Median IoU: 0.9867
- Maximum processing time: 120.31 ms

All five detection performance targets were achieved
on the selected SmartDoc test set.

These results concern document detection only,
not the complete perspective correction pipeline.

## 11. Detection Method Analysis

### Development Set

| Method | Images | Good detections |
|---|---:|---:|
| Primary | 336 | 336 |
| Strong closing | 26 | 23 |
| Otsu | 16 | 10 |
| Failed | 12 | 0 |

### Test Set

| Method | Images | Good detections |
|---|---:|---:|
| Primary | 177 | 177 |
| Strong closing | 14 | 14 |
| Otsu | 4 | 1 |
| Failed | 3 | 0 |

Strong closing improves detection coverage.

Otsu provides additional detections but is less
reliable in the presence of complex backgrounds
and reflections.

## 12. Visual Evaluation

Six representative examples were selected.

| Dataset | Image | Method | IoU |
|---|---|---|---:|
| Development | letter001_0028.jpg | primary | 0.9941 |
| Development | datasheet001_0094.jpg | otsu | 0.2796 |
| Development | datasheet001_0008.jpg | failed | 0.0000 |
| Test | magazine001_0115.jpg | strong_closing | 0.9949 |
| Test | magazine001_0185.jpg | otsu | 0.1740 |
| Test | magazine001_0101.jpg | failed | 0.0000 |

Green contours represent ground-truth annotations.
Red contours represent predicted document boundaries.

The examples were deliberately selected to illustrate
successful detections, incorrect detections and failures.
They do not constitute a random sample.

## 13. Unit Testing

The following test files were implemented:

- tests/test_preprocessing.py
- tests/test_detection.py

Execution command:

```bash
python -m pytest tests/ -v
```

Final observed result:

```text
62 passed in 0.58s
```

| Test module | Passed |
|---|---:|
| Preprocessing | 21/21 |
| Detection | 41/41 |
| Total | 62/62 |

The tests cover preprocessing, edge detection,
Hough transform, morphological closing, contour
extraction, robust detection and the public interface.

## 14. Experimental Artifacts

### Metrics

The results/metrics directory contains 11 CSV files
and one JSON file.

The final_metrics.json file centralizes the main
performance indicators and algorithm configuration.

### Visualizations

The results/images directory contains:

1. 01_configuration_comparison.png
2. 02_development_vs_test.png
3. 03_detection_distribution.png
4. 04_iou_distribution.png
5. 05_development_detection_examples.png
6. 06_test_detection_examples.png

### Experimental Notebook

notebooks/01_detection.ipynb

The notebook contains the exploratory analysis,
algorithm experiments, optimization, evaluation
and visualization workflow.

## 15. Limitations

- The dataset contains only three source videos.
- The videos share a similar background.
- The test set contains only one source video.
- Consecutive video frames are highly correlated.
- Otsu can incorrectly segment background regions.
- Reflections, blur and weak boundaries may cause
  detection failures.
- Fixed pixel-based parameters may behave differently
  at other image resolutions.
- Returning a quadrilateral does not guarantee that
  it corresponds to the actual document.
- Performance on arbitrary real-world documents
  has not yet been established.

## 16. Future Improvements

Potential improvements include:

- Testing on more diverse documents and backgrounds.
- Resolution-adaptive detection parameters.
- Improved quadrilateral quality scoring.
- Reflection and shadow handling.
- Additional validation of fallback detections.
- Integration with perspective correction.
- End-to-end evaluation of the complete scanner.

## 17. Conclusion

The document detection module successfully combines
classical computer vision techniques to automatically
extract document boundaries.

The robust detection pipeline achieved a detection
rate of 98.48%, a good detection rate of 96.97%
and a mean IoU of 0.9590 on the selected test set.

All 62 unit tests passed.

The module provides a stable public interface
for integration with the perspective correction
component of DocuScan.
