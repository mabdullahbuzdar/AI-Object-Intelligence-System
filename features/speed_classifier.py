class SpeedClassifier:

    def __init__(self, slow_limit=50, normal_limit=150):

        self.slow_limit = slow_limit
        self.normal_limit = normal_limit

        print("[INFO] Speed classification engine initialized.")

    def classify_speed(self, speed):

        if speed < self.slow_limit:
            return "Slow"

        elif speed <= self.normal_limit:
            return "Normal"

        else:
            return "Fast"

    def analyze_objects(self, analyzed_objects):

        results = []

        for item in analyzed_objects:

            speed = item.get("speed", 0)

            classification = self.classify_speed(speed)

            item["speed_category"] = classification

            results.append(item)

        return results

    def generate_summary(self, analyzed_objects):

        summary = {
            "Slow": 0,
            "Normal": 0,
            "Fast": 0
        }

        for item in analyzed_objects:

            category = item.get("speed_category", "Slow")

            if category in summary:
                summary[category] += 1

        return summary
