import cv2
import numpy as np
import sys

from pathlib import Path

# ==========================================
# PROJECT PATH CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(PROJECT_ROOT))

VIDEO_PATH = PROJECT_ROOT / "input/videos/video1.mp4.mp4"

OUTPUT_PATH = (
    PROJECT_ROOT / "output/calibration/road_mapping.jpg"
)

# ==========================================
# IMPORT CALIBRATION MODULE
# ==========================================

from features.road_speed_calibration import RoadSpeedCalibration


# ==========================================
# MAIN FUNCTION
# ==========================================

def main():

    print("\n========== ROAD MAPPING VISUALIZATION ==========\n")

    # Initialize calibration
    try:

        calibration = RoadSpeedCalibration()

    except Exception as error:

        print(f"[ERROR] Calibration initialization failed: {error}")
        return

    # Open video
    cap = cv2.VideoCapture(str(VIDEO_PATH))

    if not cap.isOpened():

        print("[ERROR] Cannot open video.")
        return

    # Read frame at 5 seconds
    cap.set(cv2.CAP_PROP_POS_MSEC, 5000)

    ret, frame = cap.read()

    cap.release()

    if not ret:

        print("[ERROR] Cannot read video frame.")
        return

    # ==========================================
    # CALIBRATION POINTS
    # ==========================================

    points = calibration.image_points.astype(np.int32)

    # Draw selected points
    for index, point in enumerate(points):

        x, y = point

        cv2.circle(
            frame,
            (x, y),
            9,
            (0, 0, 255),
            -1
        )

        cv2.putText(
            frame,
            f"P{index + 1}",
            (x + 12, y - 12),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 255),
            2
        )

    # ==========================================
    # ROAD BOUNDARIES
    # ==========================================

    left_boundary = points[[0, 2, 4]]

    right_boundary = points[[1, 3, 5]]

    cv2.polylines(
        frame,
        [left_boundary],
        False,
        (255, 0, 0),
        3
    )

    cv2.polylines(
        frame,
        [right_boundary],
        False,
        (255, 0, 0),
        3
    )

    # ==========================================
    # ROAD CENTERLINE
    # ==========================================

    center_points = []

    for index in range(3):

        center = (
            points[index * 2] +
            points[index * 2 + 1]
        ) / 2

        center_points.append(
            center.astype(np.int32)
        )

    center_points = np.array(center_points)

    cv2.polylines(
        frame,
        [center_points],
        False,
        (0, 255, 0),
        3
    )

    # ==========================================
    # TRIANGULAR MAPPING
    # ==========================================

    for image_triangle, world_triangle in calibration.triangles:

        triangle = image_triangle.astype(np.int32)

        cv2.polylines(
            frame,
            [triangle],
            True,
            (255, 255, 0),
            2
        )

    # ==========================================
    # SAVE VISUALIZATION
    # ==========================================

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    success = cv2.imwrite(
        str(OUTPUT_PATH),
        frame
    )

    if success:

        print("[SUCCESS] Calibration visualization saved.")

        print(f"[PATH] {OUTPUT_PATH}")

        print("\n========== VISUALIZATION DETAILS ==========")

        print("Image Resolution:", frame.shape[1], "x", frame.shape[0])

        print("Calibration Points:", len(points))

        print("Mapping Triangles:", len(calibration.triangles))

    else:

        print("[ERROR] Unable to save visualization image.")


# ==========================================
# PROGRAM ENTRY POINT
# ==========================================

if __name__ == "__main__":

    main()
