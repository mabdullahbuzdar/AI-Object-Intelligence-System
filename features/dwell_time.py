class DwellTimeAnalyzer:

    def __init__(self, long_stay_seconds=30):

        self.long_stay_seconds = long_stay_seconds

        self.frame_count = 0

        self.object_records = {}

        print("[INFO] Dwell time analyzer initialized.")

    def analyze(self, analyzed_objects, object_zones, fps):

        self.frame_count += 1

        events = []

        dwell_data = {}

        if fps <= 0:
            fps = 30

        for item in analyzed_objects:

            track_id = item["id"]

            object_name = item["object"]

            zone = object_zones.get(track_id, "Unknown")

            motion_status = item.get(
                "motion_status", "Unknown"
            )

            # Initialize a new object.
            if track_id not in self.object_records:

                self.object_records[track_id] = {

                    "object": object_name,

                    "first_seen": self.frame_count,

                    "last_seen": self.frame_count,

                    "current_zone": zone,

                    "zone_entry_frame": self.frame_count,

                    "zone_dwell": {},

                    "stationary_start": None,

                    "long_stay_reported": False

                }

                events.append(
                    f"Object Started Tracking: ID {track_id}"
                )

            record = self.object_records[track_id]

            record["last_seen"] = self.frame_count

            # Calculate time spent in the current zone.
            previous_zone = record["current_zone"]

            if zone != previous_zone:

                old_zone_time = (
                    self.frame_count - record["zone_entry_frame"]
                ) / fps

                record["zone_dwell"][previous_zone] = (
                    record["zone_dwell"].get(previous_zone, 0)
                    + old_zone_time
                )

                events.append(
                    f"ID {track_id} moved from "
                    f"{previous_zone} to {zone}"
                )

                record["current_zone"] = zone

                record["zone_entry_frame"] = self.frame_count

                record["long_stay_reported"] = False

            # Calculate current zone dwell time.
            current_zone_time = (
                self.frame_count - record["zone_entry_frame"]
            ) / fps

            # Detect long stay in a zone.
            if (
                current_zone_time >= self.long_stay_seconds
                and not record["long_stay_reported"]
            ):

                events.append(
                    f"Long Stay Alert: ID {track_id} "
                    f"in {zone} for "
                    f"{current_zone_time:.1f} seconds"
                )

                record["long_stay_reported"] = True

            # Stationary duration analysis.
            if motion_status == "Stationary":

                if record["stationary_start"] is None:

                    record["stationary_start"] = self.frame_count

                stopped_time = (
                    self.frame_count - record["stationary_start"]
                ) / fps

            else:

                record["stationary_start"] = None

                stopped_time = 0.0

            # Calculate total visible time.
            total_visible_time = (
                self.frame_count - record["first_seen"]
            ) / fps

            dwell_data[track_id] = {

                "object": object_name,

                "current_zone": zone,

                "total_visible_time": round(
                    total_visible_time, 2
                ),

                "current_zone_time": round(
                    current_zone_time, 2
                ),

                "stationary_time": round(
                    stopped_time, 2
                ),

                "zone_dwell": dict(record["zone_dwell"])

            }

        return events, dwell_data

    def generate_report(self, fps):

        if fps <= 0:
            fps = 30

        report = {}

        for track_id, record in self.object_records.items():

            total_time = (
                record["last_seen"] - record["first_seen"]
            ) / fps

            zone_dwell = dict(record["zone_dwell"])

            # Include time in the current zone.
            current_zone = record["current_zone"]

            current_zone_time = (
                record["last_seen"] - record["zone_entry_frame"]
            ) / fps

            zone_dwell[current_zone] = (
                zone_dwell.get(current_zone, 0)
                + current_zone_time
            )

            report[track_id] = {

                "object": record["object"],

                "total_visible_time": round(total_time, 2),

                "zone_dwell": {
                    zone: round(seconds, 2)
                    for zone, seconds in zone_dwell.items()
                }

            }

        return report
