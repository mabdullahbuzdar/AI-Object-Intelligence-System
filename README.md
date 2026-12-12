# AI Object Intelligence & Vision System (AOIVS)

### An AI-Powered Computer Vision and Video Analytics System

![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white)
![YOLO](https://img.shields.io/badge/YOLO-Object%20Detection-purple)
![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-green?logo=opencv&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-Scientific%20Computing-blue?logo=numpy&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey)
![Status](https://img.shields.io/badge/Project-Development-orange)

**AI Object Intelligence & Vision System (AOIVS)** is a Python-based computer vision project designed to detect, track, analyze, and understand objects in images and video streams.

The system combines YOLO-based object detection, object tracking, motion analysis, speed estimation, behavior analysis, zone monitoring, line crossing detection, dwell-time analysis, and anomaly detection to extract meaningful information from visual data.

Unlike a basic object detection program that only identifies objects, AOIVS aims to provide additional intelligence about object movement, activities, interactions, and behavior.

---

## Table of Contents

- [1. Project Overview](#1-project-overview)
- [2. Key Features](#2-key-features)
- [3. Technologies Used](#3-technologies-used)
- [4. System Architecture](#4-system-architecture)
- [5. Project Structure](#5-project-structure)
- [6. How the System Works](#6-how-the-system-works)
- [7. Installation](#7-installation)
- [8. Running the Project](#8-running-the-project)
- [9. Input and Output](#9-input-and-output)
- [10. Performance Testing](#10-performance-testing)
- [11. Unit Testing](#11-unit-testing)
- [12. Current Limitations](#12-current-limitations)
- [13. Future Improvements](#13-future-improvements)
- [14. Contributing](#14-contributing)
- [15. Author](#15-author)

---

## 1. Project Overview

Traditional object detection systems identify objects in images or videos but often provide limited information about what those objects are doing.

AOIVS extends this concept by combining object detection with multiple computer vision and video analytics techniques.

The system processes visual data and extracts information such as:

- What objects are present?
- Which objects are moving?
- In which direction are they moving?
- How fast are they moving?
- How long do they remain in a particular area?
- When do they cross a defined line?
- How do different objects interact?
- Are there unusual movement patterns?

By combining these capabilities, AOIVS provides a foundation for intelligent video analysis and object behavior monitoring.

### Project Objectives

1. Detect multiple objects in images and videos.
2. Assign tracking IDs to detected objects.
3. Analyze object movement and motion patterns.
4. Estimate object speed and direction.
5. Monitor object activities in predefined zones.
6. Detect line-crossing events.
7. Measure object dwell time.
8. Identify unusual movement patterns.
9. Generate structured analytics reports.
10. Build a modular and extendable computer vision system.

---

## 2. Key Features

AOIVS contains multiple computer vision and video analytics modules.

### 2.1 Object Detection

Uses YOLO-based object detection to identify objects in visual input.

Capabilities:

- Detect multiple objects in a frame.
- Identify object classes.
- Generate detection bounding boxes.
- Calculate detection confidence.
- Process video frames for continuous detection.

### 2.2 Object Tracking

Tracks detected objects across consecutive video frames using ByteTrack.

Capabilities:

- Assign unique tracking IDs.
- Maintain object identities across frames.
- Store object movement history.
- Track multiple objects simultaneously.
- Reduce identity changes during tracking.

### 2.3 Color Detection

Analyzes the dominant color of detected objects.

Capabilities:

- Extract object regions.
- Analyze color information.
- Identify dominant colors.
- Associate color information with detected objects.

### 2.4 Object Counting and Statistics

Provides information about detected objects.

Capabilities:

- Count detected objects.
- Maintain object statistics.
- Organize detections by object class.
- Provide object-count information for analysis.

### 2.5 Motion Detection and Analysis

Analyzes object movement between video frames.

Capabilities:

- Identify moving and stationary objects.
- Analyze object position changes.
- Maintain motion history.
- Display movement trails.
- Monitor object movement patterns.

### 2.6 Speed Classification

Estimates object movement speed using tracking information and time-based position changes.

Capabilities:

- Calculate approximate pixel-based speed.
- Classify movement speed.
- Identify slow and fast movement.
- Identify stationary objects.

**Note:** Speed is measured in pixels per second (px/s). It is not real-world speed in km/h unless camera calibration and scene measurements are introduced.

### 2.7 Object Behavior Analysis

Analyzes object movement to identify basic behavior patterns.

Capabilities:

- Identify stationary behavior.
- Identify moving behavior.
- Analyze movement trends.
- Categorize basic object activities.

### 2.8 Object Interaction Analysis

Examines spatial relationships between tracked objects.

Capabilities:

- Monitor distances between objects.
- Identify proximity-based interactions.
- Detect approaching and moving-away events.
- Generate interaction information.
- Identify objects moving together.
- Detect vehicle-following patterns.

### 2.9 Zone Detection

Allows object monitoring within predefined regions.

Capabilities:

- Define monitoring zones.
- Identify objects inside zones.
- Associate tracked objects with zones.
- Monitor zone occupancy.

The current implementation includes three monitoring zones:

- Zone A
- Zone B
- Zone C

### 2.10 Line Crossing Detection

Detects when tracked objects cross a predefined virtual line.

Capabilities:

- Monitor object positions relative to a line.
- Detect line-crossing events.
- Determine crossing direction.
- Support directional object counting.

### 2.11 Dwell-Time Analysis

Measures how long tracked objects remain within a monitored area.

Capabilities:

- Track object presence.
- Calculate time spent in a zone.
- Maintain dwell-time information.
- Identify objects that remain in an area for extended periods.

### 2.12 Anomaly Detection

Analyzes object movement information to identify unusual patterns.

Capabilities:

- Monitor abnormal movement patterns.
- Identify unusual speed or behavior conditions.
- Generate anomaly information.
- Support rule-based movement analysis.
- Detect restricted-zone violations.
- Identify suspicious direction changes.

### 2.13 Advanced Video Analytics

Combines information from different analysis modules.

Capabilities:

- Collect object analytics.
- Aggregate movement information.
- Summarize tracking and behavior data.
- Generate structured JSON reports.
- Summarize object categories and colors.
- Analyze movement directions and zone distribution.
- Collect interaction and anomaly statistics.

### 2.14 Object Description and Visual Question Answering Modules

The project also includes separate AI modules:

- `ai/object_description.py`
- `ai/visual_question_answering.py`

These modules provide a foundation for extending the system with AI-based object descriptions and visual question answering.

Their availability in the repository does not imply that a complete vision-language model pipeline is configured.

### 2.15 Road Speed Calibration

AOIVS also includes a road speed calibration module designed to support more advanced road-scene measurements.

Main component:

- `features/road_speed_calibration.py`

Capabilities and development work:

- Load road calibration points from a JSON configuration file.
- Work with image dimensions and scene reference points.
- Use assumed real-world road measurements as calibration references.
- Support road-scene geometry analysis.
- Provide a foundation for improving real-world vehicle speed estimation.

Calibration data is stored in:

`output/calibration/road_points.json`

**Important:** Calibration configuration and reference points do not automatically guarantee accurate real-world speed measurements. Actual accuracy requires properly measured scene dimensions, suitable camera geometry, and validation against real-world measurements.

### 2.16 Interactive Visual Question Answering

The project includes a Visual Question Answering module that provides a foundation for interacting with visual information.

The tracking workflow also includes an interactive question-answering session.

This functionality is intended to extend AOIVS beyond traditional object detection by supporting questions about visual content.

A fully integrated vision-language model is not claimed as a completed feature.

### 2.17 Professional Demo Video

AOIVS includes a professional demonstration video generated using the project's existing tracking and analytics workflow.

The demonstration contains:

- Introductory title screen.
- Project identification.
- Actual annotated video frames.
- Object detection and tracking visualization.
- Tracking IDs and object information.
- Video processing demonstration.
- Closing screen.

Demo output:

`output/demo/AOIVS_Professional_Demo.mp4`

The demonstration is generated from the project's video-processing workflow rather than being a separately simulated detection result.

---

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| YOLO | Object detection |
| ByteTrack | Multi-object tracking |
| OpenCV | Image and video processing |
| NumPy | Numerical operations |
| LAP | Tracking dependency |
| Matplotlib | Visualization and analysis support |
| PyTorch | Deep learning framework used by the detection stack |

### Main Libraries

- `ultralytics`
- `opencv-python`
- `numpy`
- `lap`

Additional packages are installed automatically through the project dependencies.

---

## 4. System Architecture

AOIVS follows a modular architecture in which different components perform specific tasks.

### Architecture Overview

```text
              INPUT DATA
                   |
          Images / Video Files
                   |
                   v
          OBJECT DETECTION
              (YOLO)
                   |
                   v
          OBJECT TRACKING
             (ByteTrack)
                   |
                   v
        TRACKED OBJECT INFORMATION
                   |
        +----------+----------+
        |          |          |
        v          v          v
      Motion     Color     Counting
     Analysis  Detection  Statistics
        |          |          |
        +----------+----------+
                   |
                   v
          BEHAVIOR ANALYSIS
                   |
        +----------+----------+
        |          |          |
        v          v          v
      Speed   Interaction    Zone
   Classification Analysis  Detection
        |          |          |
        +----------+----------+
                   |
                   v
       ADVANCED VIDEO ANALYTICS
                   |
        +----------+----------+
        |          |          |
        v          v          v
      Line     Dwell-Time   Anomaly
    Crossing    Analysis   Detection
        |          |          |
        +----------+----------+
                   |
                   v
          ANALYTICS RESULTS
                   |
                   v
             JSON REPORTS
```

### Main Components

**Core (`core/`)**

Contains the primary object detection, classification, and tracking components.

**Features (`features/`)**

Contains independent modules for object analysis, movement, behavior, interaction, and video analytics.

**AI (`ai/`)**

Contains AI-related object description and visual question answering modules.

**Utilities (`utils/`)**

Contains supporting functionality for video processing, image processing, error handling, result export, and advanced analytics.

**Tests (`tests/`)**

Contains unit tests and performance testing scripts.

**Calibration (`output/calibration/`)**

Stores road-scene calibration configuration and reference points.

**Demo (`output/demo/`)**

Stores the generated professional demonstration video.

---

## 5. Project Structure

```text
AI-Object-Intelligence-System/
│
├── ai/
│   ├── object_description.py
│   └── visual_question_answering.py
│
├── core/
│   ├── detector.py
│   ├── object_classifier.py
│   └── tracker.py
│
├── features/
│   ├── anomaly_detection.py
│   ├── color_detection.py
│   ├── dwell_time.py
│   ├── line_crossing.py
│   ├── motion_detection.py
│   ├── object_behavior.py
│   ├── object_counting.py
│   ├── object_interaction.py
│   ├── road_speed_calibration.py
│   ├── speed_classifier.py
│   └── zone_detection.py
│
├── input/
│   ├── images/
│   │   └── test.jpg
│   │
│   └── videos/
│       └── video1.mp4.mp4
│
├── models/
│
├── output/
│   ├── calibration/
│   │   └── road_points.json
│   │
│   ├── demo/
│   │   ├── create_aoivs_demo.py
│   │   └── AOIVS_Professional_Demo.mp4
│   │
│   ├── detected_images/
│   │   └── result.jpg
│   │
│   ├── detected_videos/
│   │
│   └── reports/
│       ├── advanced_analytics.json
│       ├── analysis.json
│       └── detection.json
│
├── tests/
│   ├── performance_test.py
│   └── test_modules.py
│
├── utils/
│   ├── advanced_analytics.py
│   ├── error_handler.py
│   ├── export_results.py
│   ├── image_processing.py
│   └── video_processing.py
│
├── .gitignore
├── main.py
├── requirements.txt
├── speed_test.py
├── tracking_test.py
└── README.md
```

**Note:** The structure above represents the main project directories and files. Additional test files, generated reports, and supporting files may also exist in the repository.

---

## 6. How the System Works

The system follows a sequence of processing operations.

### Step 1: Input

The system receives an image or video file from the input directories.

### Step 2: Object Detection

YOLO processes the visual data and identifies objects.

Each detection contains information such as:

- Object class
- Confidence score
- Bounding box coordinates

### Step 3: Object Tracking

ByteTrack associates detections across consecutive frames and maintains tracking IDs.

This allows the system to follow individual objects throughout a video.

### Step 4: Feature Analysis

Tracked object information is passed to different analysis modules.

These modules analyze:

- Color
- Movement
- Speed
- Direction
- Behavior
- Interactions
- Zone occupancy
- Line crossing
- Dwell time
- Anomalies

### Step 5: Analytics

The system combines relevant information to produce useful video analytics.

### Step 6: Result Export

Analysis results can be exported as structured JSON reports.

### Step 7: Calibration Support

Road calibration data can be loaded to support scene-based measurements and future improvements to real-world speed estimation.

---

## 7. Installation

Follow these instructions to install and run the project locally.

### Prerequisites

Make sure you have:

- Python 3.12 or a compatible Python version.
- Git.
- Visual Studio Code (recommended).
- Windows, Linux, or another supported Python environment.
- An internet connection for installing dependencies and obtaining required model weights when necessary.

### Step 1: Clone the Repository

```bash
git clone https://github.com/mabdullahbuzdar/AI-Object-Intelligence-System.git
```

### Step 2: Open the Project Directory

```bash
cd AI-Object-Intelligence-System
```

### Step 3: Create a Virtual Environment

```bash
python -m venv .venv
```

### Step 4: Activate the Virtual Environment

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**

```cmd
.venv\Scripts\activate.bat
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

### Step 5: Upgrade pip

```bash
python -m pip install --upgrade pip
```

### Step 6: Install Dependencies

```bash
pip install -r requirements.txt
```

This command installs the required project dependencies.

---

## 8. Running the Project

### Input Files

Place your image files inside:

```text
input/images/
```

Place your video files inside:

```text
input/videos/
```

### Run the Tracking and Analytics Test

The project includes a video tracking and analytics script:

```bash
python tracking_test.py
```

This script is used to test the tracking and analytics workflow with the configured video input.

### Run the Main Program

The project also includes:

```bash
python main.py
```

The main entry point depends on the implementation configured in `main.py`.

### Run the Performance Test

```bash
python tests/performance_test.py
```

### Run the Unit Tests

```bash
python -m unittest discover -s tests -v
```

### Run the Professional Demo Generator

If the demo generation script is available in the project root:

```bash
python create_aoivs_demo.py
```

The generated demonstration video is saved in:

```text
output/demo/AOIVS_Professional_Demo.mp4
```

### Play the Generated Demo Video

On Windows PowerShell:

```powershell
Start-Process ".\output\demo\AOIVS_Professional_Demo.mp4"
```

---

## 9. Input and Output

### Supported Input

The project is organized to work with:

- Image files such as JPG and PNG.
- Video files such as MP4 and other formats supported by the installed OpenCV video backend.

### Output Directories

**Detected Images**

```text
output/detected_images/
```

Stores processed image results.

**Detected Videos**

```text
output/detected_videos/
```

Directory reserved for processed video outputs.

**Analytics Reports**

```text
output/reports/
```

Stores structured analytics and detection reports.

**Calibration Data**

```text
output/calibration/
```

Stores road calibration configuration and reference points.

**Demo Videos**

```text
output/demo/
```

Stores the professional demonstration video and its generation script.

### Example Report Files

```text
advanced_analytics.json
analysis.json
detection.json
```

JSON reports make it easier to inspect, reuse, and process analytics information in other Python applications.

### Project Demonstration

The following image shows an example object detection result produced by the project.

![Object Detection Result](output/detected_images/result.jpg)

### Professional Video Demonstration

AOIVS also provides a generated video demonstration showing the actual tracking and analytics workflow.

**Demo file:**

`output/demo/AOIVS_Professional_Demo.mp4`

The demonstration is generated from the configured input video and includes annotated processing frames.

---

## 10. Performance Testing

The project includes a performance testing module to measure video processing speed.

### Recorded Benchmark

A recorded CPU benchmark produced the following result:

| Metric | Result |
|---|---:|
| Processed Frames | 50 |
| Processing Time | 4.84 seconds |
| Average Processing FPS | 10.33 |
| YOLO Image Size | 320 |
| Processing Device | CPU |

**Important:** These figures represent one recorded test run, not a guaranteed performance result. Actual FPS depends on hardware, video resolution, model configuration, and system load.

### Full Video Processing Demonstration

A full video-processing run was also completed using the configured input video.

| Metric | Result |
|---|---:|
| Total Processed Frames | 3,000 |
| Input Video FPS | 50 |
| Video Resolution | 1920 × 1080 |
| Unique Tracked Objects | 97 |
| Processing Device | CPU |
| Generated Demo | AOIVS_Professional_Demo.mp4 |
| Demo File Size | Approximately 123.1 MB |

These values represent a recorded development run and may vary with different hardware and configurations.

---

## 11. Unit Testing

AOIVS includes a unit testing suite for checking the initialization and behavior of its main modules.

Run:

```bash
python -m unittest discover -s tests -v
```

The previously recorded test suite contained 11 module tests, all of which passed in the development environment.

In a later development run, the expanded test suite also completed successfully, with 14 tests passing.

Test coverage includes checks related to:

- Anomaly detection.
- Advanced analytics initialization.
- Object behavior analysis.
- Direction change confirmation.
- Motion direction detection.
- Module initialization and related functionality.

### Code Compilation Check

You can also check Python files for compilation errors:

```bash
python -m compileall core features ai utils tests main.py tracking_test.py
```

A successful compilation check helps identify syntax errors before execution.

---

## 12. Current Limitations

The current project has some limitations:

- Performance depends on available CPU/GPU resources.
- Speed measurements are expressed in pixels per second rather than calibrated real-world units.
- Detection accuracy depends on the selected YOLO model and visual conditions.
- Tracking may be affected by occlusion, crowded scenes, and object appearance changes.
- Zone and line configurations may require adjustment for different camera views.
- Advanced analytics depend on the information produced by the underlying tracking and feature modules.
- Object description and visual question answering modules may require additional model integration before they can provide complete AI-based functionality.
- Road speed calibration requires suitable reference measurements and validation before real-world speed results can be considered reliable.
- Analytics results depend on detection and tracking quality, so incorrect detections can affect downstream statistics.

---

## 13. Future Improvements

Possible future development areas include:

- Real-world speed estimation through camera calibration.
- Improved object tracking and re-identification.
- More advanced anomaly detection.
- Improved behavior recognition.
- Integration of vision-language models.
- More detailed analytics and reporting.
- Better performance optimization.
- Additional automated integration tests.
- Support for live camera streams.
- Improved road-scene calibration and measurement accuracy.
- More advanced interactive visual question answering.

These are potential development directions, not claims about currently completed functionality.

---

## 14. Contributing

Contributions, suggestions, and improvements are welcome.

To contribute:

1. Fork the repository.
2. Create a new branch.
3. Make your changes.
4. Test your changes.
5. Submit a pull request.

For major changes, open an issue first to discuss the proposed improvement.

---

## 15. Author

**Muhammad Abdullah**

Computer Science Student | AI & Machine Learning Enthusiast | Computer Vision Developer

### GitHub

[github.com/mabdullahbuzdar](https://github.com/mabdullahbuzdar)

### Project Repository

[AI Object Intelligence & Vision System](https://github.com/mabdullahbuzdar/AI-Object-Intelligence-System)

---

## Acknowledgements

This project uses open-source computer vision and machine learning technologies, including:

- Ultralytics YOLO
- OpenCV
- ByteTrack
- NumPy
- PyTorch

Special thanks to the developers and communities maintaining these technologies.

---

**AI Object Intelligence & Vision System (AOIVS)**

*Turning Visual Data into Meaningful Intelligence.*