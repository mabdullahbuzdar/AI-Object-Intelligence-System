# AI Object Intelligence & Vision System (AOIVS)

An advanced Python-based computer vision system that detects, tracks, and analyzes objects in images and videos using YOLO, OpenCV, and AI-powered analytics.

## Overview

AI Object Intelligence & Vision System (AOIVS) is designed to go beyond basic object detection. It combines object tracking, motion analysis, speed classification, behavioral analysis, interaction detection, zone monitoring, and anomaly detection into one integrated system.

The project processes video footage and generates analytical reports to provide meaningful information about detected objects and their activities.

## Key Features

### 1. Object Detection
- Real-time object detection using YOLO.
- Detection of multiple object classes.
- Confidence-based filtering.

### 2. Object Tracking
- Multi-object tracking using ByteTrack.
- Unique tracking IDs.
- Object movement history.
- Movement trails.

### 3. Motion Analysis
- Movement direction detection.
- Stationary and moving object classification.
- Motion history analysis.

### 4. Speed Classification
- Object movement speed estimation in pixels per second.
- Slow, medium, and fast movement classification.

### 5. Object Behavior Analysis
- Stationary behavior detection.
- Movement behavior analysis.
- Unusual movement identification.

### 6. Object Interaction Analysis
- Nearby object detection.
- Approaching and moving-away event detection.
- Interaction analysis between tracked objects.

### 7. Zone Detection
- Multiple monitoring zones.
- Object presence monitoring.
- Restricted-zone violation detection.

### 8. Line Crossing Detection
- Virtual line monitoring.
- Left-to-right crossing detection.
- Right-to-left crossing detection.

### 9. Dwell-Time Analysis
- Tracks how long objects remain in monitored areas.
- Generates dwell-time statistics.

### 10. Anomaly Detection
- Restricted-zone violation detection.
- Suspicious direction changes.
- Unusual speed detection.

### 11. Advanced Video Analytics
- Object statistics.
- Direction statistics.
- Zone observations.
- Interaction events.
- Anomaly summaries.
- JSON report generation.

## Technologies Used

- Python
- YOLO (Ultralytics)
- OpenCV
- NumPy
- PyTorch
- ByteTrack
- Matplotlib

## Project Structure

```text
AI-Object-Intelligence-System/
│
├── ai/
│   ├── object_description.py
│   └── visual_question_answering.py
│
├── core/
│   ├── detector.py
│   ├── tracker.py
│   └── object_classifier.py
│
├── features/
│   ├── color_detection.py
│   ├── object_counting.py
│   ├── motion_detection.py
│   ├── speed_classifier.py
│   ├── object_behavior.py
│   ├── object_interaction.py
│   ├── zone_detection.py
│   ├── line_crossing.py
│   ├── dwell_time.py
│   └── anomaly_detection.py
│
├── utils/
│   ├── error_handler.py
│   ├── advanced_analytics.py
│   ├── export_results.py
│   ├── image_processing.py
│   └── video_processing.py
│
├── tests/
│   ├── test_modules.py
│   └── performance_test.py
│
├── input/
│   ├── images/
│   └── videos/
│
├── output/
│   ├── detected_images/
│   ├── detected_videos/
│   └── reports/
│
├── models/
│
├── main.py
├── tracking_test.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the Project

```bash
cd AI-Object-Intelligence-System
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Environment

Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Linux:

```bash
source .venv/bin/activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

## Input Video

Place your test video inside:

```text
input/videos/
```

Update the video path in the relevant test script if necessary.

## Run the System

Start the main application:

```bash
python main.py
```

Run the object tracking and analytics pipeline:

```bash
python tracking_test.py
```

Press `Q` to stop video processing.

## Run Tests

Execute automated module tests:

```bash
python -m unittest discover -s tests -v
```

Run the performance benchmark:

```bash
python tests/performance_test.py
```

## Performance

Initial CPU benchmark:

| Metric | Result |
|---|---:|
| Processed Frames | 50 |
| Processing Time | 4.84 seconds |
| Average FPS | 10.33 |
| YOLO Image Size | 320 |
| Processing Device | CPU |

*Performance results depend on hardware, video resolution, and model configuration.*

## Output Reports

The system generates analytical reports in:

```text
output/reports/
```

Advanced analytics are exported in JSON format:

```text
output/reports/advanced_analytics.json
```

## Future Improvements

- Improved detection accuracy.
- GPU acceleration support.
- More advanced behavioral analysis.
- Enhanced anomaly detection.
- Improved processing performance.
- Additional analytical capabilities.

## Project Status

Core object detection, tracking, analytics, and testing modules have been implemented.

Further optimization and development are ongoing.

## License

This project is available for educational and research purposes.