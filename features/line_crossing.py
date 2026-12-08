class LineCrossingAnalyzer:

    def __init__(self, line_position=0.5, threshold=10):

        self.line_position = line_position
        self.threshold = threshold

        # Store the last confirmed side of each object.
        self.object_sides = {}

        self.left_to_right = 0
        self.right_to_left = 0

        print("[INFO] Line crossing analyzer initialized.")

    def analyze(self, tracked_objects, frame_width):

        events = []

        line_x = int(frame_width * self.line_position)

        current_ids = set()

        for item in tracked_objects:

            track_id = item["id"]
            current_ids.add(track_id)

            current_x = item["position"]["x"]

            # Determine the object's current side.
            if current_x < line_x - self.threshold:
                current_side = "LEFT"

            elif current_x > line_x + self.threshold:
                current_side = "RIGHT"

            else:
                # Object is inside the threshold area.
                current_side = None

            # Initialize new object.
            if track_id not in self.object_sides:

                if current_side is not None:
                    self.object_sides[track_id] = current_side

                continue

            previous_side = self.object_sides[track_id]

            # Ignore objects inside the threshold area.
            if current_side is None:
                continue

            # Detect Left-to-Right crossing.
            if previous_side == "LEFT" and current_side == "RIGHT":

                self.left_to_right += 1

                events.append(
                    f"ID {track_id} crossed the line: LEFT -> RIGHT"
                )

            # Detect Right-to-Left crossing.
            elif previous_side == "RIGHT" and current_side == "LEFT":

                self.right_to_left += 1

                events.append(
                    f"ID {track_id} crossed the line: RIGHT -> LEFT"
                )

            # Update confirmed side.
            self.object_sides[track_id] = current_side

        # Remove disappeared objects.
        for track_id in list(self.object_sides.keys()):

            if track_id not in current_ids:

                del self.object_sides[track_id]

        total_crossings = (
            self.left_to_right + self.right_to_left
        )

        summary = {

            "left_to_right": self.left_to_right,

            "right_to_left": self.right_to_left,

            "total_crossings": total_crossings

        }

        return events, summary, line_x
