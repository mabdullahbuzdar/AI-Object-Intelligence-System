import math
from collections import defaultdict, deque


class MotionAnalyzer:

    def __init__(
        self,
        stationary_threshold=5,
        history_limit=30,
        smoothing_window=5
    ):

        """
        Initialize motion analysis engine.
        """

        self.previous_positions = {}

        self.motion_history = defaultdict(list)

        self.speed_history = defaultdict(
            lambda: deque(maxlen=smoothing_window)
        )

        self.stationary_threshold = stationary_threshold
        self.history_limit = history_limit

        print("[INFO] Motion analysis engine initialized.")

    def analyze_motion(self, tracked_objects, fps):

        """
        Analyze movement direction and speed.
        """

        if fps <= 0:
            fps = 30

        analyzed_objects = []

        for item in tracked_objects:

            track_id = item["id"]

            current_x = item["position"]["x"]
            current_y = item["position"]["y"]

            current_position = (current_x, current_y)

            # First observation
            if track_id not in self.previous_positions:

                self.previous_positions[track_id] = current_position

                self.motion_history[track_id].append(
                    current_position
                )

                item["speed"] = 0.0
                item["direction"] = "Initializing"
                item["motion_status"] = "Unknown"

                analyzed_objects.append(item)

                continue

            # Previous position
            previous_x, previous_y = (
                self.previous_positions[track_id]
            )

            # Calculate displacement
            dx = current_x - previous_x
            dy = current_y - previous_y

            distance = math.sqrt(dx**2 + dy**2)

            # Calculate raw speed
            raw_speed = distance * fps

            # Update previous position
            self.previous_positions[track_id] = current_position

            # Store speed history
            self.speed_history[track_id].append(raw_speed)

            # Calculate smoothed speed
            average_speed = sum(
                self.speed_history[track_id]
            ) / len(self.speed_history[track_id])

            # Determine movement
            if distance < self.stationary_threshold:

                direction = "Stationary"
                motion_status = "Stationary"
                speed = 0.0

            else:

                if abs(dx) > abs(dy):

                    direction = (
                        "Moving Right" if dx > 0
                        else "Moving Left"
                    )

                else:

                    direction = (
                        "Moving Down" if dy > 0
                        else "Moving Up"
                    )

                motion_status = "Moving"
                speed = round(average_speed, 2)

            # Store movement history
            self.motion_history[track_id].append(
                current_position
            )

            # Limit history size
            if len(self.motion_history[track_id]) > self.history_limit:

                self.motion_history[track_id].pop(0)

            # Add motion information
            item["speed"] = speed
            item["direction"] = direction
            item["motion_status"] = motion_status

            analyzed_objects.append(item)

        return analyzed_objects

    def get_motion_summary(self, analyzed_objects):

        """
        Generate motion statistics.
        """

        moving_objects = 0
        stationary_objects = 0

        total_speed = 0

        for item in analyzed_objects:

            if item["motion_status"] == "Moving":

                moving_objects += 1

                total_speed += item["speed"]

            elif item["motion_status"] == "Stationary":

                stationary_objects += 1

        total_objects = len(analyzed_objects)

        average_speed = (
            total_speed / moving_objects
            if moving_objects > 0 else 0
        )

        return {

            "total_objects": total_objects,

            "moving_objects": moving_objects,

            "stationary_objects": stationary_objects,

            "average_speed_pixels_per_second": round(
                average_speed, 2
            )

        }