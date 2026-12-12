import cv2
import json
from pathlib import Path


VIDEO_PATH = "input/videos/video1.mp4.mp4"

FRAME_SECOND = 5

OUTPUT_PATH = Path(
    "output/calibration/road_points.json"
)

selected_points = []

display_scale = 1.0

POINT_LABELS = [
    "Near - Left Boundary",
    "Near - Right Boundary",
    "Middle - Left Boundary",
    "Middle - Right Boundary",
    "Far - Left Boundary",
    "Far - Right Boundary"
]


def mouse_callback(event, x, y, flags, param):

    global selected_points

    if event == cv2.EVENT_LBUTTONDOWN:

        if len(selected_points) >= 6:
            return

        original_x = int(x / display_scale)
        original_y = int(y / display_scale)

        selected_points.append(
            [original_x, original_y]
        )

        index = len(selected_points) - 1

        print(
            f"Point {index + 1}: "
            f"{POINT_LABELS[index]} "
            f"({original_x}, {original_y})"
        )


def main():

    global display_scale

    cap = cv2.VideoCapture(VIDEO_PATH)

    if not cap.isOpened():

        print("[ERROR] Unable to open video.")
        return

    fps = cap.get(cv2.CAP_PROP_FPS)

    if fps <= 0:
        fps = 30

    cap.set(
        cv2.CAP_PROP_POS_MSEC,
        FRAME_SECOND * 1000
    )

    ret, frame = cap.read()

    cap.release()

    if not ret:

        print("[ERROR] Unable to read video frame.")
        return

    height, width = frame.shape[:2]

    display_scale = min(
        1200 / width,
        700 / height,
        1.0
    )

    display_frame = cv2.resize(
        frame,
        (
            int(width * display_scale),
            int(height * display_scale)
        )
    )

    window_name = "Curved Road Calibration"

    cv2.namedWindow(window_name)

    cv2.setMouseCallback(
        window_name,
        mouse_callback
    )

    print("\n========== CURVED ROAD CALIBRATION ==========")

    print("\nSelect 6 points in this order:")

    for index, label in enumerate(POINT_LABELS):
        print(f"{index + 1}. {label}")

    print("\nControls:")
    print("R = Reset")
    print("S = Save")
    print("Q = Quit")

    while True:

        output = display_frame.copy()

        for index, point in enumerate(selected_points):

            x = int(point[0] * display_scale)
            y = int(point[1] * display_scale)

            cv2.circle(
                output,
                (x, y),
                7,
                (0, 0, 255),
                -1
            )

            cv2.putText(
                output,
                str(index + 1),
                (x + 10, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 255),
                2
            )

        cv2.imshow(window_name, output)

        key = cv2.waitKey(20) & 0xFF

        if key == ord("r"):

            selected_points.clear()

            print("[INFO] All points reset.")

        elif key == ord("s"):

            if len(selected_points) != 6:

                print(
                    "[WARNING] Please select all 6 points."
                )

                continue

            calibration_data = {

                "video": VIDEO_PATH,

                "frame_second": FRAME_SECOND,

                "fps": fps,

                "image_width": width,

                "image_height": height,

                "assumed_lane_width_meters": 3.5,

                "calibration_type": "curved_road_multi_point",

                "selected_points": selected_points,

                "point_labels": POINT_LABELS

            }

            OUTPUT_PATH.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            with open(
                OUTPUT_PATH,
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    calibration_data,
                    file,
                    indent=4
                )

            print(
                "\n[SUCCESS] Calibration points saved:"
            )

            print(OUTPUT_PATH)

            break

        elif key == ord("q"):

            print("[INFO] Calibration cancelled.")
            break

    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()