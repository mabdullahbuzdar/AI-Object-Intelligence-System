import unittest

from features.motion_detection import MotionAnalyzer
from features.anomaly_detection import AnomalyDetector


class TestIntelligence(unittest.TestCase):

    def test_motion_direction_detection(self):

        analyzer = MotionAnalyzer(
            stationary_threshold=5,
            smoothing_window=5
        )

        tracked_objects = []

        positions = [
            (100, 100),
            (110, 100),
            (120, 100),
            (130, 100),
            (140, 100)
        ]

        for x, y in positions:

            tracked_objects = [{
                "id": 1,
                "object": "car",
                "position": {
                    "x": x,
                    "y": y
                }
            }]

            result = analyzer.analyze_motion(
                tracked_objects,
                fps=30
            )

        self.assertEqual(
            result[0]["direction"],
            "Moving Right"
        )

        self.assertEqual(
            result[0]["motion_status"],
            "Moving"
        )

        self.assertGreater(
            result[0]["speed"],
            0
        )

    def test_direction_change_confirmation(self):

        detector = AnomalyDetector(
            direction_confirmation_frames=3
        )

        def create_object(direction):

            return [{
                "id": 1,
                "object": "car",
                "direction": direction,
                "speed": 20,
                "motion_status": "Moving"
            }]

        # Establish initial direction
        detector.analyze(create_object("Moving Right"))

        # First opposite observation
        result1 = detector.analyze(
            create_object("Moving Left")
        )

        self.assertEqual(len(result1), 0)

        # Second opposite observation
        result2 = detector.analyze(
            create_object("Moving Left")
        )

        self.assertEqual(len(result2), 0)

        # Third opposite observation confirms change
        result3 = detector.analyze(
            create_object("Moving Left")
        )

        self.assertEqual(len(result3), 1)

        self.assertEqual(
            result3[0]["type"],
            "Suspicious Direction Change"
        )

    def test_anomaly_summary(self):

        detector = AnomalyDetector()

        anomalies = [
            {
                "type": "Unusual Speed"
            },
            {
                "type": "Unusual Speed"
            },
            {
                "type": "Suspicious Direction Change"
            }
        ]

        summary = detector.get_summary(anomalies)

        self.assertEqual(
            summary["Unusual Speed"],
            2
        )

        self.assertEqual(
            summary["Suspicious Direction Change"],
            1
        )


if __name__ == "__main__":

    unittest.main()
    