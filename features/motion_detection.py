import math
from collections import defaultdict, deque


class MotionAnalyzer:

    def __init__(
        self,
        stationary_threshold=5,
        history_limit=30,
        smoothing_window=5,
        direction_deadband=1.2,
        pixels_per_meter=None,
        max_speed_gap_frames=2,
        max_missing_frames=30
    ):

        """Initialize motion analysis and speed estimation."""

        if stationary_threshold < 0:
            raise ValueError(
                "Stationary threshold cannot be negative."
            )

        if history_limit <= 0:
            raise ValueError(
                "History limit must be positive."
            )

        if smoothing_window < 2:
            raise ValueError(
                "Smoothing window must be at least 2."
            )

        if direction_deadband <= 0:
            raise ValueError(
                "Direction deadband must be positive."
            )

        if pixels_per_meter is not None and pixels_per_meter <= 0:
            raise ValueError(
                "Pixels per meter must be positive."
            )

        if max_speed_gap_frames < 1:
            raise ValueError(
                "Maximum speed gap must be at least 1."
            )

        if max_missing_frames < 1:
            raise ValueError(
                "Maximum missing frames must be positive."
            )

        self.stationary_threshold = stationary_threshold
        self.history_limit = history_limit
        self.smoothing_window = smoothing_window
        self.direction_deadband = direction_deadband

        self.pixels_per_meter = pixels_per_meter

        self.max_speed_gap_frames = max_speed_gap_frames
        self.max_missing_frames = max_missing_frames

        # Previous object positions.
        self.previous_positions = {}

        # Position history for direction estimation.
        self.motion_history = defaultdict(
            lambda: deque(maxlen=self.history_limit)
        )

        # Smoothed speed history.
        self.speed_history = defaultdict(
            lambda: deque(maxlen=self.smoothing_window)
        )

        # Last frame in which each object was observed.
        self.last_seen = {}

        # Global frame counter.
        self.frame_count = 0

        print("[INFO] Motion analysis engine initialized.")

        if self.pixels_per_meter:
            print(
                f"[INFO] Speed calibration: "
                f"{self.pixels_per_meter} pixels/meter"
            )
        else:
            print(
                "[INFO] Real-world speed calibration not configured."
            )

        print("[INFO] Frame-gap speed correction enabled.")
        print("[INFO] Smoothed speed estimation enabled.")

    def reset_track_history(self, track_id):

        """Reset motion history after a significant tracking gap."""

        self.previous_positions.pop(track_id, None)

        self.motion_history.pop(track_id, None)

        self.speed_history.pop(track_id, None)

    def analyze_motion(self, tracked_objects, fps):

        """Calculate object speed, direction and motion status."""

        if not isinstance(fps, (int, float)) or not math.isfinite(fps) or fps <= 0:
            fps = 30

        self.frame_count += 1

        analyzed_objects = []

        active_ids = set()

        for item in tracked_objects:

            if "id" not in item or "position" not in item:
                continue

            track_id = item["id"]

            current_x = item["position"]["x"]
            current_y = item["position"]["y"]

            current_position = (
                current_x,
                current_y
            )

            active_ids.add(track_id)

            # Check when this object was last observed.
            previous_frame = self.last_seen.get(track_id)

            if previous_frame is not None:

                elapsed_frames = (
                    self.frame_count - previous_frame
                )

            else:

                elapsed_frames = 0

            # Reset history if the object disappeared for too long.
            if elapsed_frames > self.max_speed_gap_frames:

                self.reset_track_history(track_id)

            self.last_seen[track_id] = self.frame_count

            # First observation or reinitialization.
            if track_id not in self.previous_positions:

                self.previous_positions[track_id] = current_position

                self.motion_history[track_id].append(
                    current_position
                )

                item["speed"] = 0.0

                item["speed_kmh"] = (
                    0.0 if self.pixels_per_meter else None
                )

                item["direction"] = "Initializing"

                item["motion_status"] = "Unknown"

                analyzed_objects.append(item)

                continue

            # Previous position.
            previous_x, previous_y = (
                self.previous_positions[track_id]
            )

            # Calculate displacement.
            dx = current_x - previous_x
            dy = current_y - previous_y

            distance = math.sqrt(
                dx ** 2 + dy ** 2
            )

            # Correct speed using elapsed frames.
            elapsed_frames = max(1, elapsed_frames)

            raw_speed = (
                distance * fps
            ) / elapsed_frames

            # Update previous position.
            self.previous_positions[track_id] = current_position

            # Smooth speed.
            self.speed_history[track_id].append(
                raw_speed
            )

            average_speed = (
                sum(self.speed_history[track_id])
                / len(self.speed_history[track_id])
            )

            # Convert pixels per second to km/h.
            if self.pixels_per_meter:

                speed_kmh = (
                    average_speed / self.pixels_per_meter
                ) * 3.6

                speed_kmh = round(speed_kmh, 2)

            else:

                speed_kmh = None

            # Update position history.
            history = self.motion_history[track_id]

            history.append(current_position)

            # Estimate direction using recent positions.
            recent_positions = list(history)[
                -self.smoothing_window:
            ]

            start_x, start_y = recent_positions[0]

            end_x, end_y = recent_positions[-1]

            direction_dx = end_x - start_x

            direction_dy = end_y - start_y

            direction_distance = math.sqrt(
                direction_dx ** 2 + direction_dy ** 2
            )

            # Determine stationary or moving status.
            if direction_distance < self.stationary_threshold:

                direction = "Stationary"

                motion_status = "Stationary"

                speed = 0.0

                if self.pixels_per_meter:
                    speed_kmh = 0.0

            else:

                # Determine horizontal or vertical movement.
                if abs(direction_dx) > (
                    abs(direction_dy) * self.direction_deadband
                ):

                    direction = (
                        "Moving Right"
                        if direction_dx > 0
                        else "Moving Left"
                    )

                elif abs(direction_dy) > (
                    abs(direction_dx) * self.direction_deadband
                ):

                    direction = (
                        "Moving Down"
                        if direction_dy > 0
                        else "Moving Up"
                    )

                else:

                    direction = (
                        "Moving Right"
                        if direction_dx > 0
                        else "Moving Left"
                    )

                motion_status = "Moving"

                speed = round(average_speed, 2)

            # Attach motion information.
            item["speed"] = speed

            item["speed_kmh"] = speed_kmh

            item["direction"] = direction

            item["motion_status"] = motion_status

            analyzed_objects.append(item)

        # Remove objects that have been missing too long.
        self.cleanup_old_tracks(active_ids)

        return analyzed_objects

    def cleanup_old_tracks(self, active_ids=None):

        """Remove stale motion data from disappeared objects."""

        expired_ids = []

        for track_id, last_frame in self.last_seen.items():

            missed_frames = (
                self.frame_count - last_frame
            )

            if missed_frames > self.max_missing_frames:

                expired_ids.append(track_id)

        for track_id in expired_ids:

            self.last_seen.pop(track_id, None)

            self.previous_positions.pop(track_id, None)

            self.motion_history.pop(track_id, None)

            self.speed_history.pop(track_id, None)

    def get_motion_summary(self, analyzed_objects):

        """Generate motion statistics."""

        moving_objects = 0

        stationary_objects = 0

        total_speed = 0.0

        total_speed_kmh = 0.0

        calibrated_objects = 0

        for item in analyzed_objects:

            if item.get("motion_status") == "Moving":

                moving_objects += 1

                total_speed += item.get("speed", 0)

                if item.get("speed_kmh") is not None:

                    total_speed_kmh += item["speed_kmh"]

                    calibrated_objects += 1

            elif item.get("motion_status") == "Stationary":

                stationary_objects += 1

        average_speed = (
            total_speed / moving_objects
            if moving_objects > 0
            else 0
        )

        average_speed_kmh = (
            total_speed_kmh / calibrated_objects
            if calibrated_objects > 0
            else None
        )

        return {

            "total_objects": len(analyzed_objects),

            "moving_objects": moving_objects,

            "stationary_objects": stationary_objects,

            "average_speed_pixels_per_second": round(
                average_speed, 2
            ),

            "average_speed_kmh": (
                round(average_speed_kmh, 2)
                if average_speed_kmh is not None
                else None
            )

        }
