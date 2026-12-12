"""
AOIVS Professional Demo Video Generator
Runs the existing tracking_test.py pipeline and captures its annotated frames
into a polished MP4 file. It does not modify tracking_test.py.
"""

import cv2
import runpy
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = ROOT / "output" / "demo"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_VIDEO = OUTPUT_DIR / "AOIVS_Professional_Demo.mp4"
FPS_FALLBACK = 25.0
TARGET_W, TARGET_H = 1280, 720

writer = None
frame_count = 0
source_fps = FPS_FALLBACK
original_imshow = cv2.imshow
original_waitkey = cv2.waitKey
original_destroy = cv2.destroyAllWindows
started = time.time()


def fit_frame(frame):
    h, w = frame.shape[:2]
    scale = min(TARGET_W / w, TARGET_H / h)
    nw, nh = int(w * scale), int(h * scale)
    resized = cv2.resize(frame, (nw, nh), interpolation=cv2.INTER_AREA)
    canvas = __import__("numpy").zeros((TARGET_H, TARGET_W, 3), dtype="uint8")
    x, y = (TARGET_W - nw) // 2, (TARGET_H - nh) // 2
    canvas[y:y + nh, x:x + nw] = resized
    return canvas


def add_hud(frame, number):
    # Dark top/bottom bands for a consistent presentation.
    cv2.rectangle(frame, (0, 0), (TARGET_W, 48), (18, 24, 38), -1)
    cv2.rectangle(frame, (0, TARGET_H - 38), (TARGET_W, TARGET_H), (18, 24, 38), -1)
    cv2.putText(frame, "AOIVS  |  AI OBJECT INTELLIGENCE & VISION SYSTEM",
                (22, 31), cv2.FONT_HERSHEY_SIMPLEX, 0.68, (245, 248, 255), 2, cv2.LINE_AA)
    cv2.putText(frame, "YOLO  |  BYTETRACK  |  COMPUTER VISION ANALYTICS",
                (22, TARGET_H - 13), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (190, 205, 225), 1, cv2.LINE_AA)
    cv2.putText(frame, f"FRAME {number:,}", (TARGET_W - 175, 31),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (80, 220, 180), 2, cv2.LINE_AA)
    return frame


def make_title_card(title, subtitle, seconds, fps):
    import numpy as np
    frame = np.zeros((TARGET_H, TARGET_W, 3), dtype=np.uint8)
    # Subtle technical grid.
    for x in range(0, TARGET_W, 50):
        cv2.line(frame, (x, 0), (x, TARGET_H), (25, 34, 52), 1)
    for y in range(0, TARGET_H, 50):
        cv2.line(frame, (0, y), (TARGET_W, y), (25, 34, 52), 1)
    cv2.rectangle(frame, (70, 110), (TARGET_W - 70, TARGET_H - 110), (20, 31, 49), -1)
    cv2.rectangle(frame, (70, 110), (TARGET_W - 70, TARGET_H - 110), (70, 190, 170), 2)
    cv2.putText(frame, title, (115, 285), cv2.FONT_HERSHEY_DUPLEX,
                1.25, (245, 248, 255), 2, cv2.LINE_AA)
    cv2.putText(frame, subtitle, (118, 345), cv2.FONT_HERSHEY_SIMPLEX,
                0.72, (130, 220, 205), 2, cv2.LINE_AA)
    cv2.putText(frame, "OBJECT DETECTION  |  TRACKING  |  BEHAVIOR  |  ANALYTICS",
                (118, 420), cv2.FONT_HERSHEY_SIMPLEX, 0.55,
                (205, 215, 230), 1, cv2.LINE_AA)
    cv2.putText(frame, "Developed by Muhammad Abdullah Buzdar",
                (118, 520), cv2.FONT_HERSHEY_SIMPLEX, 0.55,
                (165, 180, 200), 1, cv2.LINE_AA)
    return frame


def write_repeated(frame, seconds):
    count = max(1, int(round(source_fps * seconds)))
    for _ in range(count):
        writer.write(frame)


def capture_window(_window_name, frame):
    global writer, frame_count, source_fps
    if frame is None or frame.size == 0:
        return
    if writer is None:
        # The source video FPS is read from the project's known input.
        source = cv2.VideoCapture(str(ROOT / "input" / "videos" / "video1.mp4.mp4"))
        detected_fps = source.get(cv2.CAP_PROP_FPS)
        source.release()
        source_fps = detected_fps if detected_fps and detected_fps > 1 else FPS_FALLBACK
        source_fps = min(source_fps, 30.0)  # sensible playback rate for the demo
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(str(OUTPUT_VIDEO), fourcc, source_fps,
                                 (TARGET_W, TARGET_H))
        if not writer.isOpened():
            raise RuntimeError("Could not create MP4 writer. Check OpenCV video codec support.")
        write_repeated(make_title_card(
            "AI OBJECT INTELLIGENCE",
            "AOIVS  |  PROFESSIONAL SYSTEM DEMONSTRATION",
            4, source_fps
        ), 4)

    frame_count += 1
    rendered = add_hud(fit_frame(frame.copy()), frame_count)
    writer.write(rendered)
    if frame_count % 100 == 0:
        elapsed = time.time() - started
        print(f"[DEMO] Captured {frame_count} annotated frames | {elapsed:.1f}s elapsed")


def no_wait(_delay=1):
    return -1


def main():
    global writer
    video = ROOT / "input" / "videos" / "video1.mp4.mp4"
    if not video.exists():
        raise FileNotFoundError(f"Input video not found: {video}")

    print("=" * 64)
    print(" AOIVS PROFESSIONAL DEMO VIDEO GENERATOR")
    print("=" * 64)
    print(f"[INFO] Input : {video}")
    print(f"[INFO] Output: {OUTPUT_VIDEO}")
    print("[INFO] Existing AOIVS tracking pipeline will run unchanged.")
    print("[INFO] Processing all frames; this may take several minutes.")

    cv2.imshow = capture_window
    cv2.waitKey = no_wait
    cv2.destroyAllWindows = lambda: None

    try:
        runpy.run_path(str(ROOT / "tracking_test.py"), run_name="__main__")
    finally:
        cv2.imshow = original_imshow
        cv2.waitKey = original_waitkey
        cv2.destroyAllWindows = original_destroy

    if writer is not None:
        ending = make_title_card(
            "DEMO COMPLETED",
            f"{frame_count:,} annotated frames processed  |  Analytics report saved",
            4, source_fps
        )
        write_repeated(ending, 4)
        writer.release()
        writer = None

    if not OUTPUT_VIDEO.exists() or OUTPUT_VIDEO.stat().st_size == 0:
        raise RuntimeError("No demo video was produced. Check the AOIVS run output above.")

    duration = frame_count / source_fps if source_fps else 0
    print("\n" + "=" * 64)
    print("[SUCCESS] AOIVS demo video created.")
    print(f"[OUTPUT] {OUTPUT_VIDEO}")
    print(f"[FRAMES] {frame_count:,}")
    print(f"[DURATION] Approximately {duration + 8:.1f} seconds")
    print(f"[SIZE] {OUTPUT_VIDEO.stat().st_size / (1024 * 1024):.1f} MB")
    print("=" * 64)


if __name__ == "__main__":
    main()
