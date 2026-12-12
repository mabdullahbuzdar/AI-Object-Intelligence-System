from collections import deque


class ObjectBehaviorAnalyzer:

    def __init__(
        self,
        fps=30,
        stopped_seconds=2,
        missing_frames=15,
        direction_confirm_frames=5,
        sudden_stop_speed=80,
        acceleration_threshold=100,
        speed_smoothing_window=3,
        acceleration_confirm_frames=3,
        minimum_track_age=5,
        acceleration_window_frames=8,
        direction_min_track_age=8
    ):

        if fps <= 0:
            raise ValueError("FPS must be positive.")

        if stopped_seconds <= 0:
            raise ValueError("Stopped duration must be positive.")

        if missing_frames < 1:
            raise ValueError("Missing frames must be at least 1.")

        if direction_confirm_frames < 1:
            raise ValueError("Direction confirmation must be at least 1.")

        if speed_smoothing_window < 1:
            raise ValueError("Speed smoothing window must be at least 1.")

        if acceleration_confirm_frames < 1:
            raise ValueError("Acceleration confirmation must be at least 1.")

        if acceleration_window_frames < 2:
            raise ValueError("Acceleration window must be at least 2.")

        if minimum_track_age < 1 or direction_min_track_age < 1:
            raise ValueError("Track age must be at least 1.")

        self.fps = fps
        self.stopped_frames = int(fps * stopped_seconds)
        self.missing_frames = missing_frames

        self.direction_confirm_frames = direction_confirm_frames
        self.direction_min_track_age = direction_min_track_age

        self.sudden_stop_speed = sudden_stop_speed
        self.acceleration_threshold = acceleration_threshold
        self.speed_smoothing_window = speed_smoothing_window
        self.acceleration_confirm_frames = acceleration_confirm_frames
        self.minimum_track_age = minimum_track_age
        self.acceleration_window_frames = acceleration_window_frames

        self.object_states = {}
        self.frame_count = 0

        print("[INFO] Object behavior analyzer initialized.")
        print("[INFO] Smoothed acceleration detection enabled.")
        print("[INFO] Stable direction confirmation enabled.")
        print(
            f"[INFO] Direction confirmation: "
            f"{self.direction_confirm_frames} frames."
        )

    def is_opposite_direction(self, previous, current):

        opposite_pairs = {
            ("Moving Right", "Moving Left"),
            ("Moving Left", "Moving Right"),
            ("Moving Up", "Moving Down"),
            ("Moving Down", "Moving Up")
        }

        return (previous, current) in opposite_pairs

    def analyze(self, tracked_objects):

        self.frame_count += 1

        current_ids = set()
        analyzed_objects = []
        events = []

        for item in tracked_objects:

            track_id = item["id"]
            current_ids.add(track_id)

            direction = item.get("direction", "Unknown")
            motion_status = item.get("motion_status", "Unknown")

            speed = max(0, float(item.get("speed", 0) or 0))
            object_name = item.get("object", "Unknown")

            if track_id not in self.object_states:

                self.object_states[track_id] = {

                    "first_seen": self.frame_count,
                    "last_seen": self.frame_count,

                    "stationary_frames": 0,

                    "last_direction": None,
                    "candidate_direction": None,
                    "direction_count": 0,

                    "previous_speed": None,

                    "speed_history": deque(
                        maxlen=self.speed_smoothing_window
                    ),

                    "acceleration_history": deque(
                        maxlen=self.acceleration_window_frames + 1
                    ),

                    "acceleration_count": 0,
                    "acceleration_reported": False,

                    "sudden_stop_reported": False,
                    "long_stop_reported": False
                }

                events.append(
                    f"Object Entered: ID {track_id} ({object_name})"
                )

            state = self.object_states[track_id]

            missing_frames = (
                self.frame_count - state["last_seen"]
            )

            if missing_frames > 1:

                state["previous_speed"] = None
                state["speed_history"].clear()
                state["acceleration_history"].clear()

                state["acceleration_count"] = 0
                state["acceleration_reported"] = False

                state["candidate_direction"] = None
                state["direction_count"] = 0

            state["last_seen"] = self.frame_count

            track_age = (
                self.frame_count - state["first_seen"] + 1
            )

            behavior = "Moving"

            # 1. Sudden stopping detection

            if (
                motion_status == "Stationary"
                and state["previous_speed"] is not None
                and state["previous_speed"] >= self.sudden_stop_speed
                and not state["sudden_stop_reported"]
            ):

                events.append(
                    f"Sudden Stop: ID {track_id} ({object_name})"
                )

                behavior = "Sudden Stop"
                state["sudden_stop_reported"] = True

            elif motion_status == "Moving":

                state["sudden_stop_reported"] = False

            # 2. Stationary and long-stop detection

            if motion_status == "Stationary":

                state["stationary_frames"] += 1

                if state["stationary_frames"] >= self.stopped_frames:

                    behavior = "Stopped"

                    if not state["long_stop_reported"]:

                        stopped_seconds = (
                            state["stationary_frames"] / self.fps
                        )

                        events.append(
                            f"Long Stationary: ID {track_id} "
                            f"({stopped_seconds:.1f} seconds)"
                        )

                        state["long_stop_reported"] = True

                elif behavior != "Sudden Stop":

                    behavior = "Stationary"

            else:

                state["stationary_frames"] = 0
                state["long_stop_reported"] = False

                if motion_status == "Moving":

                    if behavior != "Sudden Stop":
                        behavior = "Moving"

                else:

                    behavior = "Unknown"

            # 3. Acceleration detection

            if motion_status == "Moving":

                state["speed_history"].append(speed)

                smoothed_speed = (
                    sum(state["speed_history"])
                    / len(state["speed_history"])
                )

                state["acceleration_history"].append(
                    (self.frame_count, smoothed_speed)
                )

                history = state["acceleration_history"]

                if (
                    len(history) >= self.acceleration_window_frames + 1
                    and track_age >= self.minimum_track_age
                ):

                    first_frame, first_speed = history[0]
                    last_frame, last_speed = history[-1]

                    elapsed_frames = last_frame - first_frame

                    if elapsed_frames > 0:

                        elapsed_seconds = elapsed_frames / self.fps

                        acceleration = (
                            last_speed - first_speed
                        ) / elapsed_seconds

                        if acceleration >= self.acceleration_threshold:

                            state["acceleration_count"] += 1

                        else:

                            state["acceleration_count"] = 0
                            state["acceleration_reported"] = False

                        if (
                            state["acceleration_count"]
                            >= self.acceleration_confirm_frames
                            and not state["acceleration_reported"]
                        ):

                            events.append(
                                f"Rapid Acceleration: ID {track_id} "
                                f"({acceleration:.2f} px/s²)"
                            )

                            state["acceleration_reported"] = True

                            if behavior == "Moving":
                                behavior = "Rapid Acceleration"

                state["previous_speed"] = smoothed_speed

            else:

                state["speed_history"].clear()
                state["acceleration_history"].clear()

                state["previous_speed"] = None
                state["acceleration_count"] = 0
                state["acceleration_reported"] = False

            # 4. Stable direction and U-turn detection

            valid_directions = {
                "Moving Right",
                "Moving Left",
                "Moving Up",
                "Moving Down"
            }

            if direction in valid_directions:

                previous_direction = state["last_direction"]

                if previous_direction is None:

                    state["last_direction"] = direction

                elif direction != previous_direction:

                    if state["candidate_direction"] == direction:

                        state["direction_count"] += 1

                    else:

                        state["candidate_direction"] = direction
                        state["direction_count"] = 1

                    if (
                        state["direction_count"]
                        >= self.direction_confirm_frames
                        and track_age >= self.direction_min_track_age
                    ):

                        if self.is_opposite_direction(
                            previous_direction,
                            direction
                        ):

                            events.append(
                                f"U-Turn Detected: ID {track_id} "
                                f"({previous_direction} -> {direction})"
                            )

                            behavior = "U-Turn"

                        else:

                            events.append(
                                f"Direction Changed: ID {track_id} "
                                f"({previous_direction} -> {direction})"
                            )

                            if behavior == "Moving":
                                behavior = "Direction Changed"

                        state["last_direction"] = direction
                        state["candidate_direction"] = None
                        state["direction_count"] = 0

                else:

                    state["candidate_direction"] = None
                    state["direction_count"] = 0

            else:

                state["candidate_direction"] = None
                state["direction_count"] = 0

            item["behavior"] = behavior
            analyzed_objects.append(item)

        # 5. Object exit detection

        exited_ids = []

        for track_id, state in self.object_states.items():

            if track_id not in current_ids:

                missing = (
                    self.frame_count - state["last_seen"]
                )

                if missing >= self.missing_frames:

                    events.append(
                        f"Object Exited: ID {track_id}"
                    )

                    exited_ids.append(track_id)

        for track_id in exited_ids:
            del self.object_states[track_id]

        return analyzed_objects, events