import sys
from pathlib import Path
import cv2
import time

# Add the project root directory to Python's import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.tracker import ObjectTracker


VIDEO_PATH = PROJECT_ROOT / "input" / "videos" / "video1.mp4.mp4"
TEST_FRAMES = 50


def main():

    cap = cv2.VideoCapture(str(VIDEO_PATH))

    if not cap.isOpened():
        print("[ERROR] Unable to open video.")
        return

    tracker = ObjectTracker()

    processed_frames = 0
    start_time = time.time()

    print("\n[INFO] Starting performance test...")

    while processed_frames < TEST_FRAMES:

        ret, frame = cap.read()

        if not ret:
            break

        tracker.track(frame)
        processed_frames += 1

        print(f"\rProcessed Frames: {processed_frames}", end="")

    elapsed_time = time.time() - start_time

    fps = processed_frames / elapsed_time if elapsed_time > 0 else 0

    cap.release()

    print("\n\n========== PERFORMANCE REPORT ==========")
    print("Processed Frames:", processed_frames)
    print("Processing Time:", round(elapsed_time, 2), "seconds")
    print("Average Processing FPS:", round(fps, 2))
    print("YOLO Image Size:", tracker.image_size)
    print("Device: CPU")
    print("========================================")


if __name__ == "__main__":
    main()
