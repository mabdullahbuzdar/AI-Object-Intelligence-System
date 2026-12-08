# AI Object Intelligence & Vision System (AOIVS)

An advanced Python-based computer vision system designed to detect, track, monitor, and analyze objects in images and videos using YOLO, OpenCV, ByteTrack, and AI-powered analytics.

---

## Overview

**AI Object Intelligence & Vision System (AOIVS)** goes beyond traditional object detection by combining multiple computer vision and video analytics capabilities into one integrated system.

It detects and tracks multiple objects, analyzes their movements and behaviors, monitors specific zones, identifies unusual activities, and generates analytical reports.

The primary goal is to transform visual information into meaningful insights through intelligent object analysis.

---

## Key Features

### 1. Object Detection
- Object detection using YOLO.
- Detection of multiple object classes.
- Confidence-based detection filtering.

### 2. Object Tracking
- Multi-object tracking using ByteTrack.
- Unique tracking IDs.
- Object movement history.
- Movement trail visualization.

### 3. Motion Analysis
- Movement direction detection.
- Stationary and moving object classification.
- Motion history analysis.

### 4. Speed Classification
- Object speed estimation in pixels per second.
- Slow, medium, and fast movement classification.

### 5. Object Behavior Analysis
- Stationary behavior detection.
- Movement behavior analysis.
- Unusual movement identification.

### 6. Object Interaction Analysis
- Nearby object detection.
- Approaching object detection.
- Moving-away event detection.
- Interaction analysis between tracked objects.

### 7. Zone Detection
- Multiple monitoring zones.
- Object presence monitoring.
- Restricted-zone violation detection.

### 8. Line Crossing Detection
- Virtual line monitoring.
- Left-to-right crossing detection.
- Right-to-left crossing detection.
- Directional crossing statistics.

### 9. Dwell-Time Analysis
- Tracks how long objects remain in monitored areas.
- Generates dwell-time statistics.

### 10. Anomaly Detection
- Restricted-zone violation detection.
- Suspicious direction change detection.
- Unusual speed detection.

### 11. Advanced Video Analytics
- Object statistics.
- Direction statistics.
- Zone observations.
- Interaction event summaries.
- Anomaly summaries.
- JSON report generation.

### 12. Error Handling
- Video file validation.
- Image file validation.
- Invalid file detection.
- Exception handling and resource cleanup.

---

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| YOLO | Object detection |
| OpenCV | Image and video processing |
| ByteTrack | Multi-object tracking |
| NumPy | Numerical operations |
| PyTorch | Deep learning framework |
| Matplotlib | Visualization and analysis |

---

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
│   │   └── .gitkeep
│   └── videos/
│       └── .gitkeep
│
├── output/
│   ├── detected_images/
│   │   └── .gitkeep
│   ├── detected_videos/
│   │   └── .gitkeep
│   └── reports/
│       └── .gitkeep
│
├── models/
│   └── .gitkeep
│
├── main.py
├── tracking_test.py
├── speed_test.py
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/mabdullahbuzdar/AI-Object-Intelligence-System.git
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

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

**Linux:**

```bash
source .venv/bin/activate
```

### 5. Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

---

## Model Setup

The project uses a YOLO model for object detection.

The model weights are not included in this repository.

Place your compatible YOLO model inside the project root or the appropriate model directory.

For example:

```text
AI-Object-Intelligence-System/
└── yolo11n.pt
```

Ensure that the model path in the relevant Python module matches the location of your model.

---

## Input Data

Place your test images inside:

```text
input/images/
```

Place your test videos inside:

```text
input/videos/
```

Update the input paths in the relevant Python scripts when necessary.

**Note:** Sample videos and images are not included in this repository.

---

## Running the System

### Run the Main Application

```bash
python main.py
```

### Run Object Tracking and Video Analytics

```bash
python tracking_test.py
```

Press `Q` to stop video processing.

---

## Testing

### Run Automated Module Tests

```bash
python -m unittest discover -s tests -v
```

The automated test suite checks the initialization of the main system modules.

### Run Performance Benchmark

```bash
python tests/performance_test.py
```

This benchmark measures the processing speed of the object tracking pipeline.

---

## Performance Results

The following results were obtained during a 50-frame CPU benchmark:

| Metric | Result |
|---|---:|
| Processed Frames | 50 |
| Processing Time | 4.84 seconds |
| Average Processing FPS | 10.33 |
| YOLO Image Size | 320 |
| Processing Device | CPU |

*Actual performance may vary depending on hardware specifications, video resolution, model configuration, and input data.*

---

## Output and Reports

The system stores generated outputs in the following directories:

```text
output/
├── detected_images/
├── detected_videos/
└── reports/
```

Advanced analytics reports are exported in JSON format.

Example:

```text
output/reports/advanced_analytics.json
```

Reports may include:

- Object statistics.
- Movement directions.
- Zone observations.
- Line crossing statistics.
- Interaction events.
- Anomaly detection summaries.

---

## Future Improvements

- Improved object detection accuracy.
- GPU acceleration support.
- Advanced behavioral analysis.
- Enhanced anomaly detection.
- Improved processing performance.
- Additional computer vision capabilities.
- More comprehensive automated testing.

---

## Project Status

**Development Status: Active**

The project currently includes object detection, multi-object tracking, motion analysis, behavioral analysis, zone monitoring, line crossing, dwell-time analysis, anomaly detection, advanced analytics, and automated module tests.

Further development and optimization are ongoing.

---

## Project Demonstration

### Object Detection Result

The following image shows an example of the system's object detection output.

![Object Detection Result](output/detected_images/result.jpg)


## License

This project is available for educational and research purposes.

---

## Author

**Muhammad Abdullah Buzdar**

GitHub: https://github.com/mabdullahbuzdar

Project Repository: https://github.com/mabdullahbuzdar/AI-Object-Intelligence-System