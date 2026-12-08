from pathlib import Path
import cv2


class ErrorHandler:

    @staticmethod
    def validate_video(video_path):

        path = Path(video_path)

        if not path.exists():
            print(f"[ERROR] Video file not found: {video_path}")
            return False

        cap = cv2.VideoCapture(str(path))

        if not cap.isOpened():
            print(f"[ERROR] Unable to open video: {video_path}")
            cap.release()
            return False

        cap.release()
        print("[SUCCESS] Video file validated.")
        return True

    @staticmethod
    def validate_image(image_path):

        path = Path(image_path)

        if not path.exists():
            print(f"[ERROR] Image file not found: {image_path}")
            return False

        image = cv2.imread(str(path))

        if image is None:
            print(f"[ERROR] Unable to read image: {image_path}")
            return False

        print("[SUCCESS] Image file validated.")
        return True