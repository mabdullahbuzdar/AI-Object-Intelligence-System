class AnomalyDetector:

    def __init__(
        self,
        fps=30,
        max_speed=350,
        long_stop_duration=10,
        expected_direction=None
    ):

        self.fps = fps if fps > 0 else 30
        self.max_speed = max_speed
        self.long_stop_duration = long_stop_duration
        self.expected_direction = expected_direction

        self.stationary_frames = {}
        self.previous_directions = {}
        self.active_alerts = set()

        print("[INFO] Anomaly detector initialized.")

    def analyze(self, tracked_objects, zone_events=None):

        anomalies = []
        current_alerts = set()

        if zone_events is None:
            zone_events = []

        current_ids = set()

        def add_alert(key, anomaly):

            current_alerts.add(key)

            if key not in self.active_alerts:
                anomalies.append(anomaly)

        for item in tracked_objects:

            track_id = item["id"]
            object_name = item["object"]

            current_ids.add(track_id)

            speed = item.get("speed", 0)
            direction = item.get("direction", "Unknown")
            motion_status = item.get("motion_status", "Unknown")
            behavior = item.get("behavior", "Unknown")

            # 1. Unusual Speed Detection
            if speed > self.max_speed:

                add_alert(
                    ("speed", track_id),
                    {
                        "id": track_id,
                        "object": object_name,
                        "type": "Unusual Speed",
                        "message": (
                            f"ID {track_id} ({object_name}) "
                            f"moving unusually fast: {speed:.2f} px/s"
                        )
                    }
                )

            # 2. Wrong-Way Movement Detection
            if self.expected_direction in ["RIGHT", "LEFT"]:

                horizontal_direction = None

                if "Right" in direction:
                    horizontal_direction = "RIGHT"

                elif "Left" in direction:
                    horizontal_direction = "LEFT"

                if (
                    horizontal_direction is not None
                    and horizontal_direction != self.expected_direction
                ):

                    add_alert(
                        ("wrong_way", track_id),
                        {
                            "id": track_id,
                            "object": object_name,
                            "type": "Wrong-Way Movement",
                            "message": (
                                f"ID {track_id} ({object_name}) "
                                f"moving in the wrong direction: {direction}"
                            )
                        }
                    )

            # 3. Unusual Stopping Detection
            if motion_status == "Stationary" or behavior == "Stopped":

                self.stationary_frames[track_id] = (
                    self.stationary_frames.get(track_id, 0) + 1
                )

                stopped_seconds = (
                    self.stationary_frames[track_id] / self.fps
                )

                if stopped_seconds >= self.long_stop_duration:

                    add_alert(
                        ("stopping", track_id),
                        {
                            "id": track_id,
                            "object": object_name,
                            "type": "Unusual Stopping",
                            "message": (
                                f"ID {track_id} ({object_name}) "
                                f"stopped for {stopped_seconds:.1f} seconds"
                            )
                        }
                    )

            else:
                self.stationary_frames.pop(track_id, None)

            # 4. Suspicious Direction Change
            previous_direction = self.previous_directions.get(track_id)

            valid_directions = [
                "Unknown",
                "Initializing",
                "Stationary"
            ]

            if (
                previous_direction is not None
                and direction not in valid_directions
                and previous_direction not in valid_directions
                and direction != previous_direction
            ):

                anomalies.append({
                    "id": track_id,
                    "object": object_name,
                    "type": "Suspicious Direction Change",
                    "message": (
                        f"ID {track_id} changed direction "
                        f"from {previous_direction} to {direction}"
                    )
                })

            if direction not in valid_directions:
                self.previous_directions[track_id] = direction

        # 5. Restricted Zone Violation
        for event in zone_events:

            if "Restricted Area Alert" in event:

                key = ("restricted_zone", event)

                add_alert(
                    key,
                    {
                        "id": None,
                        "object": "Unknown",
                        "type": "Restricted Zone Violation",
                        "message": event
                    }
                )

        # Clean up objects that are no longer being tracked
        for track_id in list(self.stationary_frames):

            if track_id not in current_ids:
                del self.stationary_frames[track_id]

        for track_id in list(self.previous_directions):

            if track_id not in current_ids:
                del self.previous_directions[track_id]

        # Remember currently active alerts to prevent repeated messages
        self.active_alerts = current_alerts

        return anomalies

    def get_summary(self, anomalies):

        summary = {}

        for anomaly in anomalies:

            anomaly_type = anomaly["type"]

            summary[anomaly_type] = (
                summary.get(anomaly_type, 0) + 1
            )

        return summary