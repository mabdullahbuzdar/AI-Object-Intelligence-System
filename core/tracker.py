import cv2
import math

from ultralytics import YOLO
from collections import defaultdict, deque, Counter


class ObjectTracker:

    def __init__(
        self,
        model_path="yolo11n.pt",
        confidence=0.40,
        image_size=320,
        device="cpu",
        max_history=50,
        max_missed_frames=30,
        class_history_size=10,
        movement_threshold=5,
        direction_smoothing_window=5
    ):

        """Initialize YOLO object tracking using ByteTrack."""

        if not 0 < confidence <= 1:
            raise ValueError("Confidence must be between 0 and 1.")

        if image_size <= 0:
            raise ValueError("Image size must be positive.")

        if max_history <= 0:
            raise ValueError("Maximum history must be positive.")

        if max_missed_frames < 0:
            raise ValueError("Maximum missed frames cannot be negative.")

        if class_history_size <= 0:
            raise ValueError("Class history size must be positive.")

        if movement_threshold < 0:
            raise ValueError("Movement threshold cannot be negative.")

        if direction_smoothing_window < 2:
            raise ValueError(
                "Direction smoothing window must be at least 2."
            )

        self.model = YOLO(model_path)

        self.confidence = confidence
        self.image_size = image_size
        self.device = device

        self.max_history = max_history
        self.max_missed_frames = max_missed_frames
        self.class_history_size = class_history_size

        self.movement_threshold = movement_threshold
        self.direction_smoothing_window = direction_smoothing_window

        self.previous_positions = {}

        self.track_history = defaultdict(
            lambda: deque(maxlen=self.max_history)
        )

        self.last_seen = {}

        self.class_history = defaultdict(
            lambda: deque(maxlen=self.class_history_size)
        )

        self.stable_classes = {}

        self.frame_count = 0

        print("[INFO] Object tracking engine initialized.")
        print(f"[INFO] YOLO inference image size: {self.image_size}")
        print(f"[INFO] Device: {self.device}")
        print("[INFO] ByteTrack tracking enabled.")
        print("[INFO] Stable class prediction enabled.")
        print("[INFO] Smoothed movement estimation enabled.")

    def validate_frame(self, frame):

        """Validate an input video frame."""

        if frame is None:
            raise ValueError("Invalid frame: frame is None.")

        if not hasattr(frame, "shape"):
            raise ValueError("Invalid frame format.")

        if len(frame.shape) != 3:
            raise ValueError("Frame must be a color image.")

        if frame.shape[2] != 3:
            raise ValueError("Frame must have 3 color channels.")

        if frame.size == 0:
            raise ValueError("Frame is empty.")

    def get_stable_class(self, track_id, class_id):

        """Reduce class-label fluctuations using recent predictions."""

        history = self.class_history[track_id]

        history.append(class_id)

        counts = Counter(history)

        highest_count = max(counts.values())

        candidates = [
            class_id
            for class_id, count in counts.items()
            if count == highest_count
        ]

        previous_class = self.stable_classes.get(track_id)

        # Preserve the previous stable class when tied.
        if previous_class in candidates:
            stable_class_id = previous_class
        else:
            stable_class_id = candidates[0]

        self.stable_classes[track_id] = stable_class_id

        return stable_class_id

    def track(self, frame):

        """Detect and track objects in a video frame."""

        self.validate_frame(frame)

        self.frame_count += 1

        results = self.model.track(
            source=frame,
            persist=True,
            tracker="bytetrack.yaml",
            conf=self.confidence,
            imgsz=self.image_size,
            device=self.device,
            verbose=False
        )

        tracked_objects = []

        for result in results:

            if result.boxes is None:
                continue

            if result.boxes.id is None:
                continue

            for box in result.boxes:

                if box.id is None:
                    continue

                x1, y1, x2, y2 = map(
                    int,
                    box.xyxy[0].tolist()
                )

                if x2 <= x1 or y2 <= y1:
                    continue

                track_id = int(box.id[0])

                raw_class_id = int(box.cls[0])

                class_id = self.get_stable_class(
                    track_id,
                    raw_class_id
                )

                object_name = self.model.names[class_id]

                confidence = round(
                    float(box.conf[0]) * 100,
                    2
                )

                center_x = (x1 + x2) // 2
                center_y = (y1 + y2) // 2

                current_position = (
                    center_x,
                    center_y
                )

                movement = self.get_movement(
                    track_id,
                    current_position
                )

                self.last_seen[track_id] = self.frame_count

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

        self.cleanup_old_tracks()

        return tracked_objects

    def get_movement(self, track_id, current_position):

        """Estimate movement using recent tracked positions."""

        history = self.track_history[track_id]

        history.append(current_position)

        if len(history) < 2:
            return "Initializing"

        # Use recent positions to reduce frame-to-frame noise.
        recent_positions = list(
            history
        )[-self.direction_smoothing_window:]

        start_x, start_y = recent_positions[0]

        end_x, end_y = recent_positions[-1]

        dx = end_x - start_x
        dy = end_y - start_y

        distance = math.sqrt(dx ** 2 + dy ** 2)

        if distance < self.movement_threshold:
            return "Stationary"

        if abs(dx) > abs(dy):

            return (
                "Moving Right"
                if dx > 0
                else "Moving Left"
            )

        return (
            "Moving Down"
            if dy > 0
            else "Moving Up"
        )

    def cleanup_old_tracks(self):

        """Remove tracking data for IDs missing too long."""

        expired_ids = []

        for track_id, last_frame in self.last_seen.items():

            missed_frames = self.frame_count - last_frame

            if missed_frames > self.max_missed_frames:
                expired_ids.append(track_id)

        for track_id in expired_ids:

            self.last_seen.pop(track_id, None)

            self.previous_positions.pop(track_id, None)

            self.track_history.pop(track_id, None)

            self.class_history.pop(track_id, None)

            self.stable_classes.pop(track_id, None)

    def draw_tracking(self, frame, tracked_objects):

        """Draw bounding boxes, IDs and movement on video."""

        self.validate_frame(frame)

        output = frame.copy()

        height, width = output.shape[:2]

        for item in tracked_objects:

            box = item.get("bounding_box")

            if not box:
                continue

            x1 = max(0, min(box["x1"], width - 1))
            y1 = max(0, min(box["y1"], height - 1))

            x2 = max(0, min(box["x2"], width - 1))
            y2 = max(0, min(box["y2"], height - 1))

            if x2 <= x1 or y2 <= y1:
                continue

            track_id = item.get("id", "Unknown")

            object_name = item.get("object", "Unknown")

            confidence = item.get("confidence", 0)

            movement = item.get("movement", "Unknown")

            label = (
                f"ID {track_id}: "
                f"{object_name} "
                f"{confidence}%"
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
                movement,
                (
                    x1,
                    y1 - 5 if y1 > 20 else y1 + 20
                ),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 255),
                2
            )

        return output