from collections import Counter


class ObjectCounter:

    def __init__(self):

        """Initialize object counting engine."""

        print("[INFO] Object counting engine initialized.")

    def count_objects(self, detections):

        """
        Count objects according to their categories.
        """

        counts = Counter(
            item["object"] for item in detections
        )

        return dict(counts)

    def total_objects(self, detections):

        """Calculate total detected objects."""

        return len(detections)

    def count_by_color(self, detections):

        """Count objects according to their colors."""

        color_counts = Counter(
            item.get("color", "Unknown")
            for item in detections
        )

        return dict(color_counts)

    def average_confidence(self, detections):

        """Calculate average detection confidence."""

        if not detections:
            return 0

        total_confidence = sum(
            item["confidence"] for item in detections
        )

        return round(
            total_confidence / len(detections), 2
        )

    def object_percentages(self, detections):

        """Calculate percentage of each object category."""

        total = len(detections)

        if total == 0:
            return {}

        counts = self.count_objects(detections)

        percentages = {}

        for name, count in counts.items():

            percentages[name] = round(
                (count / total) * 100, 2
            )

        return percentages

    def generate_report(self, detections):

        """Generate complete object analysis report."""

        report = {

            "total_objects": self.total_objects(detections),

            "objects_by_category": self.count_objects(detections),

            "objects_by_color": self.count_by_color(detections),

            "average_confidence": self.average_confidence(detections),

            "object_percentages": self.object_percentages(detections)

        }

        return report