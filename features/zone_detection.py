class ZoneAnalyzer:

    def __init__(self):

        # Coordinates are normalized (0.0 to 1.0).
        # This allows zones to work with different video resolutions.

        self.zones = {

            "Zone A": (0.0, 0.0, 0.33, 1.0),

            "Zone B": (0.33, 0.0, 0.66, 1.0),

            "Zone C": (0.66, 0.0, 1.0, 1.0)

        }

        # Restricted area inside Zone B.
        self.restricted_zone = (
            0.40, 0.15,
            0.60, 0.85
        )

        self.previous_zones = {}

        self.restricted_objects = set()

        print("[INFO] Zone analyzer initialized.")

    def get_zone(self, x, y, width, height):

        # Convert pixel coordinates into normalized coordinates.

        nx = x / width
        ny = y / height

        for zone_name, bounds in self.zones.items():

            x1, y1, x2, y2 = bounds

            if (
                x1 <= nx < x2
                and y1 <= ny <= y2
            ):

                return zone_name

        return None

    def is_inside_restricted_zone(
        self,
        x,
        y,
        width,
        height
    ):

        nx = x / width
        ny = y / height

        x1, y1, x2, y2 = self.restricted_zone

        return (
            x1 <= nx <= x2
            and y1 <= ny <= y2
        )

    def analyze(self, tracked_objects, frame_shape):

        height, width = frame_shape[:2]

        events = []

        object_zones = {}

        occupancy = {
            zone_name: 0
            for zone_name in self.zones
        }

        current_restricted_objects = set()

        for item in tracked_objects:

            track_id = item["id"]

            x = item["position"]["x"]
            y = item["position"]["y"]

            current_zone = self.get_zone(
                x,
                y,
                width,
                height
            )

            object_zones[track_id] = current_zone

            # Count objects inside each zone.
            if current_zone is not None:

                occupancy[current_zone] += 1

            previous_zone = self.previous_zones.get(
                track_id
            )

            # First detection or entry into a zone.
            if (
                current_zone is not None
                and previous_zone is None
            ):

                events.append(
                    f"Object Entered: ID {track_id} -> {current_zone}"
                )

            # Object changed its zone.
            elif current_zone != previous_zone:

                if previous_zone is not None:

                    events.append(
                        f"Object Exited: ID {track_id} -> {previous_zone}"
                    )

                if current_zone is not None:

                    events.append(
                        f"Object Entered: ID {track_id} -> {current_zone}"
                    )

                    if previous_zone is not None:

                        events.append(
                            f"Zone Transition: ID {track_id} "
                            f"{previous_zone} -> {current_zone}"
                        )

            # Restricted area detection.
            inside_restricted = self.is_inside_restricted_zone(
                x,
                y,
                width,
                height
            )

            if inside_restricted:

                current_restricted_objects.add(track_id)

                if track_id not in self.restricted_objects:

                    events.append(
                        f"Restricted Area Alert: ID {track_id}"
                    )

            # Update object's latest zone.
            if current_zone is not None:

                self.previous_zones[track_id] = current_zone

            else:

                self.previous_zones.pop(track_id, None)

        # Update restricted zone tracking.
        self.restricted_objects = current_restricted_objects

        return events, occupancy, object_zones