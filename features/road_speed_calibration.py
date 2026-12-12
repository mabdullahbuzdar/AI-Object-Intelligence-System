import cv2
import json
import math
import numpy as np

from pathlib import Path
from collections import defaultdict, deque


class RoadSpeedCalibration:

    def __init__(
        self,
        calibration_path="output/calibration/road_points.json",
        history_size=10
    ):

        self.calibration_path = Path(calibration_path)

        self.history_size = history_size

        self.image_points = []
        self.world_points = []

        self.triangles = []

        self.speed_history = defaultdict(
            lambda: deque(maxlen=history_size)
        )

        self.position_history = {}

        self.road_width = None
        self.section_distances = None

        self.metric_calibration_enabled = False

        self.load_calibration()

        self.build_mapping()

        print("[INFO] Road speed calibration initialized.")

        if self.metric_calibration_enabled:
            print("[INFO] Verified metric calibration enabled.")
        else:
            print(
                "[WARNING] Metric calibration is not verified. "
                "Real km/h calculation is disabled."
            )

    # ==========================================
    # LOAD CALIBRATION
    # ==========================================

    def load_calibration(self):

        if not self.calibration_path.exists():

            raise FileNotFoundError(
                f"Calibration file not found: "
                f"{self.calibration_path}"
            )

        with open(
            self.calibration_path,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        points = data.get("selected_points", [])

        labels = data.get("point_labels", [])

        if len(points) != 6:

            raise ValueError(
                "Exactly 6 calibration points are required."
            )

        if len(labels) != 6:

            raise ValueError(
                "Exactly 6 point labels are required."
            )

        width = data.get("image_width")
        height = data.get("image_height")

        if not width or not height:

            raise ValueError(
                "Image dimensions missing from calibration file."
            )

        self.image_width = int(width)
        self.image_height = int(height)

        # ======================================
        # VALIDATE AND REORDER POINTS
        # ======================================

        point_map = {}

        for point, label in zip(points, labels):

            normalized_label = label.strip().lower()

            if normalized_label in point_map:

                raise ValueError(
                    f"Duplicate calibration label: {label}"
                )

            point_map[normalized_label] = point

        required_labels = [
            "far - left boundary",
            "far - right boundary",
            "middle - left boundary",
            "middle - right boundary",
            "near - left boundary",
            "near - right boundary"
        ]

        for label in required_labels:

            if label not in point_map:

                raise ValueError(
                    f"Missing calibration point: {label}"
                )

        ordered_points = [
            point_map["far - left boundary"],
            point_map["far - right boundary"],

            point_map["middle - left boundary"],
            point_map["middle - right boundary"],

            point_map["near - left boundary"],
            point_map["near - right boundary"]
        ]

        self.image_points = np.array(
            ordered_points,
            dtype=np.float32
        )

        # Validate image coordinates.

        for x, y in self.image_points:

            if not (
                0 <= x < self.image_width
                and
                0 <= y < self.image_height
            ):

                raise ValueError(
                    f"Calibration point outside image: {(x, y)}"
                )

        # ======================================
        # LOAD VERIFIED METRIC MEASUREMENTS
        # ======================================

        verified = data.get(
            "metric_calibration_verified",
            False
        )

        road_width = data.get("road_width_meters")

        distances = data.get(
            "section_distances_meters"
        )

        if verified and road_width and distances:

            if len(distances) != 3:

                raise ValueError(
                    "Three measured section distances are required."
                )

            distances = [
                float(value)
                for value in distances
            ]

            road_width = float(road_width)

            if road_width <= 0:

                raise ValueError(
                    "Road width must be positive."
                )

            if not (
                distances[0] < distances[1] < distances[2]
            ):

                raise ValueError(
                    "Section distances must increase from Far to Near."
                )

            self.road_width = road_width

            self.section_distances = distances

            self.metric_calibration_enabled = True

        else:

            # Relative mapping only.
            # These coordinates are NOT meters.

            self.road_width = 1.0

            self.section_distances = [
                0.0,
                1.0,
                2.0
            ]

            self.metric_calibration_enabled = False

        self.world_points = np.array(
            [
                [0, self.section_distances[0]],
                [self.road_width, self.section_distances[0]],

                [0, self.section_distances[1]],
                [self.road_width, self.section_distances[1]],

                [0, self.section_distances[2]],
                [self.road_width, self.section_distances[2]]
            ],
            dtype=np.float32
        )

        print("[INFO] Calibration points loaded.")

        print("[INFO] Point order: Far -> Middle -> Near.")

    # ==========================================
    # BARYCENTRIC COORDINATES
    # ==========================================

    @staticmethod
    def barycentric_coordinates(point, triangle):

        x, y = point

        a, b, c = triangle

        denominator = (
            (b[1] - c[1]) * (a[0] - c[0])
            +
            (c[0] - b[0]) * (a[1] - c[1])
        )

        if abs(denominator) < 1e-8:

            return None

        alpha = (
            (b[1] - c[1]) * (x - c[0])
            +
            (c[0] - b[0]) * (y - c[1])
        ) / denominator

        beta = (
            (c[1] - a[1]) * (x - c[0])
            +
            (a[0] - c[0]) * (y - c[1])
        ) / denominator

        gamma = 1.0 - alpha - beta

        return alpha, beta, gamma

    # ==========================================
    # BUILD ROAD MAPPING
    # ==========================================

    def build_mapping(self):

        triangle_indices = [
            (0, 1, 2),
            (1, 3, 2),

            (2, 3, 4),
            (3, 5, 4)
        ]

        self.triangles.clear()

        for indices in triangle_indices:

            image_triangle = self.image_points[
                list(indices)
            ]

            world_triangle = self.world_points[
                list(indices)
            ]

            self.triangles.append(
                (
                    image_triangle,
                    world_triangle
                )
            )

        print("[INFO] Piecewise road mapping created.")

    # ==========================================
    # PIXEL TO WORLD
    # ==========================================

    def pixel_to_world(self, x, y):

        point = (
            float(x),
            float(y)
        )

        for image_triangle, world_triangle in self.triangles:

            weights = self.barycentric_coordinates(
                point,
                image_triangle
            )

            if weights is None:
                continue

            if not all(
                -0.001 <= weight <= 1.001
                for weight in weights
            ):

                continue

            world_position = np.zeros(2)

            for index, weight in enumerate(weights):

                world_position += (
                    weight * world_triangle[index]
                )

            return (
                float(world_position[0]),
                float(world_position[1])
            )

        return None

    # ==========================================
    # CALCULATE OBJECT SPEED
    # ==========================================

    def calculate_speed(
        self,
        track_id,
        x,
        y,
        frame_number,
        fps
    ):

        # Do not report speed without real measurements.

        if not self.metric_calibration_enabled:

            return None

        if fps <= 0:

            return None

        current_position = self.pixel_to_world(
            x,
            y
        )

        if current_position is None:

            self.position_history.pop(
                track_id,
                None
            )

            return None

        previous = self.position_history.get(
            track_id
        )

        self.position_history[track_id] = (
            current_position,
            frame_number
        )

        if previous is None:

            return None

        previous_position, previous_frame = previous

        elapsed_frames = (
            frame_number - previous_frame
        )

        if elapsed_frames <= 0:

            return None

        elapsed_seconds = elapsed_frames / fps

        dx = (
            current_position[0]
            -
            previous_position[0]
        )

        dy = (
            current_position[1]
            -
            previous_position[1]
        )

        distance = math.sqrt(
            dx ** 2 + dy ** 2
        )

        speed_kmh = (
            distance / elapsed_seconds
        ) * 3.6

        self.speed_history[track_id].append(
            speed_kmh
        )

        average_speed = (
            sum(self.speed_history[track_id])
            /
            len(self.speed_history[track_id])
        )

        return round(
            average_speed,
            2
        )

    # ==========================================
    # CALCULATE MULTIPLE OBJECT SPEEDS
    # ==========================================

    def calculate_objects_speed(
        self,
        tracked_objects,
        frame_number,
        fps
    ):

        for item in tracked_objects:

            track_id = item.get("id")

            bbox = item.get("bounding_box")

            if track_id is None or bbox is None:

                continue

            try:

                x = (
                    float(bbox["x1"])
                    +
                    float(bbox["x2"])
                ) / 2

                y = float(bbox["y2"])

            except (KeyError, TypeError, ValueError):

                continue

            speed = self.calculate_speed(
                track_id,
                x,
                y,
                frame_number,
                fps
            )

            item["estimated_speed_kmh"] = speed

        return tracked_objects

    # ==========================================
    # RESET SINGLE TRACK
    # ==========================================

    def reset_track(self, track_id):

        self.position_history.pop(
            track_id,
            None
        )

        self.speed_history.pop(
            track_id,
            None
        )

    # ==========================================
    # RESET ALL TRACKS
    # ==========================================

    def reset(self):

        self.position_history.clear()

        self.speed_history.clear()