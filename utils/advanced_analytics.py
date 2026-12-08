from collections import Counter


class AdvancedAnalytics:

    def __init__(self):

        self.total_frames = 0
        self.unique_objects = set()

        self.object_counts = Counter()
        self.color_counts = Counter()
        self.zone_counts = Counter()

        self.anomaly_counts = Counter()
        self.interaction_counts = Counter()
        self.direction_counts = Counter()

        self.left_to_right = 0
        self.right_to_left = 0

        self.dwell_times = {}

        print("[INFO] Advanced analytics initialized.")

    def update(
        self,
        tracked_objects=None,
        object_zones=None,
        anomalies=None,
        interactions=None,
        crossing_summary=None,
        dwell_data=None
    ):

        self.total_frames += 1

        tracked_objects = tracked_objects or []
        object_zones = object_zones or {}
        anomalies = anomalies or []
        interactions = interactions or []
        crossing_summary = crossing_summary or {}
        dwell_data = dwell_data or {}

        # 1. Object Statistics
        for item in tracked_objects:

            track_id = item.get("id")
            object_name = item.get("object", "Unknown")
            color = item.get("color", "Unknown")
            direction = item.get("direction", "Unknown")

            self.unique_objects.add(track_id)

            self.object_counts[object_name] += 1
            self.color_counts[color] += 1

            if direction not in [
                "Unknown",
                "Initializing",
                "Stationary"
            ]:

                self.direction_counts[direction] += 1

        # 2. Zone Statistics
        for track_id, zone in object_zones.items():

            if isinstance(zone, dict):
                zone = zone.get("zone", "Unknown")

            if zone:
                self.zone_counts[zone] += 1

        # 3. Anomaly Statistics
        for anomaly in anomalies:

            anomaly_type = anomaly.get("type", "Unknown")

            self.anomaly_counts[anomaly_type] += 1

        # 4. Interaction Statistics
        for interaction in interactions:

            if isinstance(interaction, dict):

                interaction_types = interaction.get(
                    "interaction",
                    interaction.get("type", "Unknown")
                )

                if isinstance(interaction_types, str):
                    interaction_types = [interaction_types]

                for interaction_type in interaction_types:
                    self.interaction_counts[interaction_type] += 1

            else:
                self.interaction_counts[str(interaction)] += 1

        # 5. Line Crossing Statistics
        self.left_to_right = max(
            self.left_to_right,
            crossing_summary.get("left_to_right", 0)
        )

        self.right_to_left = max(
            self.right_to_left,
            crossing_summary.get("right_to_left", 0)
        )

        # 6. Dwell Time Statistics
        for track_id, data in dwell_data.items():

            if isinstance(data, dict):
                self.dwell_times[str(track_id)] = data.copy()

    def generate_report(self):

        return {

            "video_analytics": {

                "total_frames": self.total_frames,

                "total_unique_objects": len(self.unique_objects),

                "objects_by_category": dict(self.object_counts),

                "objects_by_color": dict(self.color_counts),

                "movement_directions": dict(self.direction_counts),

                "zone_distribution": dict(self.zone_counts),

                "line_crossing": {

                    "left_to_right": self.left_to_right,

                    "right_to_left": self.right_to_left,

                    "total_crossings": (
                        self.left_to_right + self.right_to_left
                    )
                },

                "anomaly_statistics": dict(self.anomaly_counts),

                "interaction_statistics": dict(self.interaction_counts),

                "dwell_time_analysis": self.dwell_times
            }
        }

    def print_report(self):

        report = self.generate_report()
        analytics = report["video_analytics"]

        print("\n======================================")
        print("       ADVANCED VIDEO ANALYTICS")
        print("======================================")

        print(f"Total Frames: {analytics['total_frames']}")

        print(
            f"Unique Objects: "
            f"{analytics['total_unique_objects']}"
        )

        print("\nObjects by Category:")

        for name, count in analytics["objects_by_category"].items():
            print(f"{name}: {count} observations")

        print("\nObjects by Color:")

        for color, count in analytics["objects_by_color"].items():
            print(f"{color}: {count} observations")

        print("\nMovement Directions:")

        for direction, count in analytics["movement_directions"].items():
            print(f"{direction}: {count} observations")

        print("\nZone Distribution:")

        for zone, count in analytics["zone_distribution"].items():
            print(f"{zone}: {count} observations")

        print("\nLine Crossing:")

        print(f"Left to Right: {analytics['line_crossing']['left_to_right']}")
        print(f"Right to Left: {analytics['line_crossing']['right_to_left']}")
        print(f"Total Crossings: {analytics['line_crossing']['total_crossings']}")

        print("\nAnomaly Statistics:")

        for name, count in analytics["anomaly_statistics"].items():
            print(f"{name}: {count}")

        print("\nInteraction Statistics:")

        for name, count in analytics["interaction_statistics"].items():
            print(f"{name}: {count}")

        print("\n======================================")

        return report