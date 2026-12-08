import cv2
from ultralytics import YOLO
from collections import defaultdict
import math


class ObjectTracker:

    def __init__(
        self,
        model_path="yolo11n.pt",
        confidence=0.40,
        image_size=320
    ):

        """Initialize YOLO object tracking using ByteTrack."""

        self.model = YOLO(model_path)
        self.confidence = confidence
        self.image_size = image_size

        self.previous_positions = {}
        self.track_history = defaultdict(list)

        # Limit tracking history to prevent unlimited memory growth
        self.max_history = 50

        print("[INFO] Object tracking engine initialized.")
        print(f"[INFO] YOLO inference image size: {self.image_size}")

    def track(self, frame):

        """Detect and track objects in a video frame."""

        results = self.model.track(
            source=frame,
            persist=True,
            tracker="bytetrack.yaml",
            conf=self.confidence,
            imgsz=self.image_size,
            device="cpu",
            verbose=False
        )

        tracked_objects = []

        for result in results:

            if result.boxes is None or result.boxes.id is None:
                continue

            boxes = result.boxes

            for box in boxes:

                x1, y1, x2, y2 = map(
                    int, box.xyxy[0].tolist()
                )

                track_id = int(box.id[0])

                class_id = int(box.cls[0])
                object_name = self.model.names[class_id]

                confidence = round(
                    float(box.conf[0]) * 100, 2
                )

                center_x = (x1 + x2) // 2
                center_y = (y1 + y2) // 2

                current_position = (center_x, center_y)

                movement = self.get_movement(
                    track_id,
                    current_position
                )

                # Maintain limited tracking history
                history = self.track_history[track_id]
                history.append(current_position)

                if len(history) > self.max_history:
                    history.pop(0)

                tracked_objects.append({

                    "id": track_id,
                    "object": object_name,
                    "confidence": confidence,

                    "position": {
                        "x": center_x,
                        "y": center_y
                    },

                    "bounding_box": {
                        "x1": x1,
                        "y1": y1,
                        "x2": x2,
                        "y2": y2
                    },

                    "movement": movement

                })

        return tracked_objects

    def get_movement(self, track_id, current_position):

        """Estimate object movement direction."""

        if track_id not in self.previous_positions:

            self.previous_positions[track_id] = current_position

            return "Initializing"

        previous_x, previous_y = self.previous_positions[track_id]

        current_x, current_y = current_position

        dx = current_x - previous_x
        dy = current_y - previous_y

        distance = math.sqrt(dx**2 + dy**2)

        self.previous_positions[track_id] = current_position

        if distance < 5:
            return "Stationary"

        if abs(dx) > abs(dy):

            return "Moving Right" if dx > 0 else "Moving Left"

        else:

            return "Moving Down" if dy > 0 else "Moving Up"

    def draw_tracking(self, frame, tracked_objects):

        """Draw bounding boxes, IDs and movement on video."""

        output = frame.copy()

        for item in tracked_objects:

            box = item["bounding_box"]

            x1, y1 = box["x1"], box["y1"]
            x2, y2 = box["x2"], box["y2"]

            label = (
                f'ID {item["id"]}: '
                f'{item["object"]} '
                f'{item["confidence"]}%'
            )

            cv2.rectangle(
                output,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                2
            )

            cv2.putText(
                output,
                label,
                (x1, max(y1 - 25, 20)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (0, 255, 0),
                2
            )

            cv2.putText(
                output,
                item["movement"],
                (x1, y1 - 5 if y1 > 20 else y1 + 20),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 255),
                2
            )

        return output
