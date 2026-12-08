from collections import defaultdict


class ObjectBehaviorAnalyzer:

    def __init__(
        self,
        fps=30,
        stopped_seconds=2,
        missing_frames=15,
        direction_confirm_frames=3
    ):

        self.fps = fps

        self.stopped_frames = int(
            fps * stopped_seconds
        )

        self.missing_frames = missing_frames

        self.direction_confirm_frames = direction_confirm_frames

        self.object_states = {}

        self.frame_count = 0

        print("[INFO] Object behavior analyzer initialized.")

    def analyze(self, tracked_objects):

        self.frame_count += 1

        current_ids = set()

        analyzed_objects = []

        events = []

        for item in tracked_objects:

            track_id = item["id"]

            current_ids.add(track_id)

            direction = item.get("direction", "Unknown")

            motion_status = item.get(
                "motion_status", "Unknown"
            )

            # New object detection
            if track_id not in self.object_states:

                self.object_states[track_id] = {

                    "first_seen": self.frame_count,

                    "last_seen": self.frame_count,

                    "stationary_frames": 0,

                    "last_direction": None,

                    "candidate_direction": None,

                    "direction_count": 0,

                    "entry_reported": False

                }

                events.append(
                    f"Object Entered: ID {track_id} ({item['object']})"
                )

                self.object_states[track_id]["entry_reported"] = True

            state = self.object_states[track_id]

            state["last_seen"] = self.frame_count

            behavior = "Moving"

            # Stopping detection
            if motion_status == "Stationary":

                state["stationary_frames"] += 1

                if state["stationary_frames"] >= self.stopped_frames:

                    behavior = "Stopped"

                else:

                    behavior = "Stationary"

            else:

                state["stationary_frames"] = 0

                if motion_status == "Moving":

                    behavior = "Moving"

                else:

                    behavior = "Unknown"

            # Direction change detection
            valid_directions = [
                "Moving Right",
                "Moving Left",
                "Moving Up",
                "Moving Down"
            ]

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

                    if state["direction_count"] >= self.direction_confirm_frames:

                        events.append(
                            f"Direction Changed: ID {track_id} "
                            f"({previous_direction} -> {direction})"
                        )

                        state["last_direction"] = direction

                        state["candidate_direction"] = None

                        state["direction_count"] = 0

                        behavior = "Direction Changed"

                else:

                    state["candidate_direction"] = None

                    state["direction_count"] = 0

            # Add behavior information
            item["behavior"] = behavior

            analyzed_objects.append(item)

        # Object exit detection
        exited_ids = []

        for track_id, state in self.object_states.items():

            if track_id not in current_ids:

                missing = self.frame_count - state["last_seen"]

                if missing >= self.missing_frames:

                    events.append(
                        f"Object Exited: ID {track_id}"
                    )

                    exited_ids.append(track_id)

        # Remove exited objects from memory
        for track_id in exited_ids:

            del self.object_states[track_id]

        return analyzed_objects, events