import unittest

from core.detector import ObjectDetector
from core.tracker import ObjectTracker
from features.motion_detection import MotionAnalyzer
from features.speed_classifier import SpeedClassifier
from features.object_behavior import ObjectBehaviorAnalyzer
from features.object_interaction import ObjectInteractionAnalyzer
from features.zone_detection import ZoneAnalyzer
from features.line_crossing import LineCrossingAnalyzer
from features.dwell_time import DwellTimeAnalyzer
from features.anomaly_detection import AnomalyDetector
from utils.advanced_analytics import AdvancedAnalytics


class TestAOIVSModules(unittest.TestCase):

    def test_detector_initialization(self):
        detector = ObjectDetector()
        self.assertIsNotNone(detector)

    def test_tracker_initialization(self):
        tracker = ObjectTracker()
        self.assertIsNotNone(tracker)

    def test_motion_analyzer_initialization(self):
        analyzer = MotionAnalyzer()
        self.assertIsNotNone(analyzer)

    def test_speed_classifier_initialization(self):
        classifier = SpeedClassifier()
        self.assertIsNotNone(classifier)

    def test_behavior_analyzer_initialization(self):
        analyzer = ObjectBehaviorAnalyzer()
        self.assertIsNotNone(analyzer)

    def test_interaction_analyzer_initialization(self):
        analyzer = ObjectInteractionAnalyzer()
        self.assertIsNotNone(analyzer)

    def test_zone_analyzer_initialization(self):
        analyzer = ZoneAnalyzer()
        self.assertIsNotNone(analyzer)

    def test_line_crossing_initialization(self):
        analyzer = LineCrossingAnalyzer()
        self.assertIsNotNone(analyzer)

    def test_dwell_time_initialization(self):
        analyzer = DwellTimeAnalyzer()
        self.assertIsNotNone(analyzer)

    def test_anomaly_detector_initialization(self):
        detector = AnomalyDetector()
        self.assertIsNotNone(detector)

    def test_advanced_analytics_initialization(self):
        analytics = AdvancedAnalytics()
        self.assertIsNotNone(analytics)


if __name__ == "__main__":
    unittest.main(verbosity=2)