import math


class SpeedClassifier:

    def __init__(
        self,
        slow_limit=50,
        normal_limit=150
    ):

        if slow_limit < 0:
            raise ValueError(
                "Slow limit cannot be negative."
            )

        if normal_limit <= slow_limit:
            raise ValueError(
                "Normal limit must be greater than slow limit."
            )

        self.slow_limit = slow_limit
        self.normal_limit = normal_limit

        print("[INFO] Speed classification engine initialized.")

        print(
            f"[INFO] Relative speed limits: "
            f"Slow < {slow_limit} px/s, "
            f"Normal <= {normal_limit} px/s"
        )

    # ==========================================
    # CLASSIFY SPEED
    # ==========================================

    def classify_speed(self, speed):

        if speed is None:

            return "Unknown"

        try:

            speed = float(speed)

        except (TypeError, ValueError):

            return "Unknown"

        if not math.isfinite(speed) or speed < 0:

            return "Unknown"

        if speed == 0:

            return "Stationary"

        if speed < self.slow_limit:

            return "Slow"

        elif speed <= self.normal_limit:

            return "Normal"

        else:

            return "Fast"

    # ==========================================
    # ANALYZE OBJECTS
    # ==========================================

    def analyze_objects(self, analyzed_objects):

        results = []

        for item in analyzed_objects:

            speed = item.get("speed")

            classification = self.classify_speed(
                speed
            )

            item["speed_category"] = classification

            # Explicitly identify speed measurement type.
            item["speed_unit"] = "px/s"

            item["speed_type"] = "Relative"

            results.append(item)

        return results

    # ==========================================
    # GENERATE SUMMARY
    # ==========================================

    def generate_summary(self, analyzed_objects):

        summary = {
            "Stationary": 0,
            "Slow": 0,
            "Normal": 0,
            "Fast": 0,
            "Unknown": 0
        }

        for item in analyzed_objects:

            category = item.get(
                "speed_category",
                "Unknown"
            )

            if category in summary:

                summary[category] += 1

            else:

                summary["Unknown"] += 1

        return summary
