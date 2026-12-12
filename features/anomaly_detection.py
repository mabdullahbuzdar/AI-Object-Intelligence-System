class AnomalyDetector:

    def __init__(
        self,
        fps=30,
        max_speed=350,
        long_stop_duration=10,
        expected_direction=None,
        direction_confirmation_frames=5,
        direction_alert_cooldown=15
    ):

        self.fps = fps if fps > 0 else 30

        self.max_speed = max_speed
        self.long_stop_duration = long_stop_duration
        self.expected_direction = expected_direction

        self.direction_confirmation_frames = max(
            1, direction_confirmation_frames
        )

        self.direction_alert_cooldown = max(
            0, direction_alert_cooldown
        )

        self.stationary_frames = {}

        self.previous_directions = {}

        self.candidate_directions = {}

        self.last_direction_alert_frame = {}

        self.active_alerts = set()

        self.frame_count = 0

        print("[INFO] Anomaly detector initialized.")
        print("[INFO] Stable direction confirmation enabled.")
        print(
            f"[INFO] Direction confirmation: "
            f"{self.direction_confirmation_frames} frames."
        )
        print(
            f"[INFO] Direction alert cooldown: "
            f"{self.direction_alert_cooldown} frames."
        )

    def analyze(self, tracked_objects, zone_events=None):

        self.frame_count += 1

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

            object_name = item.get("object", "Unknown")

            current_ids.add(track_id)

            speed = float(item.get("speed", 0) or 0)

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

            # 4. Stable Direction Change Detection

            valid_directions = {
                "Moving Right",
                "Moving Left",
                "Moving Up",
                "Moving Down"
            }

            if direction in valid_directions:

                previous_direction = self.previous_directions.get(
                    track_id
                )

                # Establish initial direction

                if previous_direction is None:

                    self.previous_directions[track_id] = direction

                    self.candidate_directions.pop(track_id, None)

                # Direction returned to previous state

                elif direction == previous_direction:

                    self.candidate_directions.pop(track_id, None)

                else:

                    candidate = self.candidate_directions.get(track_id)

                    # Start or update candidate direction

                    if (
                        candidate is None
                        or candidate["direction"] != direction
                    ):

                        self.candidate_directions[track_id] = {
                            "direction": direction,
                            "frames": 1
                        }

                    else:

                        candidate["frames"] += 1

                    candidate = self.candidate_directions[track_id]

                    # Confirm direction change

                    if (
                        candidate["frames"]
                        >= self.direction_confirmation_frames
                    ):

                        last_alert_frame = (
                            self.last_direction_alert_frame.get(track_id)
                        )

                        cooldown_passed = (
                            last_alert_frame is None
                            or self.frame_count - last_alert_frame
                            >= self.direction_alert_cooldown
                        )

                        # Update baseline after confirmation

                        self.previous_directions[track_id] = direction

                        self.candidate_directions.pop(track_id, None)

                        # Report only if cooldown has passed

                        if cooldown_passed:

                            anomalies.append({
                                "id": track_id,
                                "object": object_name,
                                "type": "Suspicious Direction Change",
                                "message": (
                                    f"ID {track_id} changed direction "
                                    f"from {previous_direction} to {direction}"
                                )
                            })

                            self.last_direction_alert_frame[track_id] = (
                                self.frame_count
                            )

            else:

                self.candidate_directions.pop(track_id, None)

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

        # 6. Clean up objects no longer tracked

        for track_id in list(self.stationary_frames):

            if track_id not in current_ids:
                del self.stationary_frames[track_id]

        for track_id in list(self.previous_directions):

            if track_id not in current_ids:
                del self.previous_directions[track_id]

        for track_id in list(self.candidate_directions):

            if track_id not in current_ids:
                del self.candidate_directions[track_id]

        for track_id in list(self.last_direction_alert_frame):

            if track_id not in current_ids:
                del self.last_direction_alert_frame[track_id]

        # Update active alerts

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