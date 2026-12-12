import cv2
import numpy as np
import json

from pathlib import Path

from core.tracker import ObjectTracker

from features.color_detection import ColorDetector
from features.motion_detection import MotionAnalyzer
from features.speed_classifier import SpeedClassifier
from features.object_behavior import ObjectBehaviorAnalyzer
from features.object_interaction import ObjectInteractionAnalyzer
from features.zone_detection import ZoneAnalyzer
from features.line_crossing import LineCrossingAnalyzer
from features.dwell_time import DwellTimeAnalyzer
from features.anomaly_detection import AnomalyDetector

from utils.advanced_analytics import AdvancedAnalytics
from utils.error_handler import ErrorHandler

# Phase 16: AI Object Intelligence
from ai.object_description import ObjectDescriptionGenerator
from ai.visual_question_answering import VisualQuestionAnswering


def draw_motion_trails(frame, motion_history):

    for track_id, positions in motion_history.items():

        if len(positions) < 2:
            continue

        points = np.array(positions, dtype=np.int32)

        cv2.polylines(
            frame,
            [points],
            isClosed=False,
            color=(255, 0, 255),
            thickness=2
        )

        current_position = tuple(points[-1])

        cv2.circle(
            frame,
            current_position,
            5,
            (0, 255, 255),
            -1
        )

    return frame


def draw_zones(frame, zone_analyzer, occupancy):

    height, width = frame.shape[:2]

    zone_positions = [
        int(width * 0.33),
        int(width * 0.66)
    ]

    for x in zone_positions:

        cv2.line(
            frame,
            (x, 0),
            (x, height),
            (255, 255, 0),
            2
        )

    zone_labels = [
        ("Zone A", 10),
        ("Zone B", int(width * 0.33) + 10),
        ("Zone C", int(width * 0.66) + 10)
    ]

    for zone_name, x in zone_labels:

        label = f"{zone_name}: {occupancy[zone_name]}"

        cv2.putText(
            frame,
            label,
            (x, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            2
        )

    rx1, ry1, rx2, ry2 = zone_analyzer.restricted_zone

    cv2.rectangle(
        frame,
        (int(rx1 * width), int(ry1 * height)),
        (int(rx2 * width), int(ry2 * height)),
        (0, 0, 255),
        2
    )

    cv2.putText(
        frame,
        "RESTRICTED",
        (int(rx1 * width), max(20, int(ry1 * height) - 10)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (0, 0, 255),
        2
    )

    return frame


def draw_line_crossing(frame, line_x, summary):

    height, width = frame.shape[:2]

    cv2.line(
        frame,
        (line_x, 0),
        (line_x, height),
        (0, 255, 0),
        3
    )

    cv2.putText(
        frame,
        "COUNTING LINE",
        (max(10, line_x - 100), height - 20),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (0, 255, 0),
        2
    )

    cv2.putText(
        frame,
        f"Left -> Right: {summary['left_to_right']}",
        (10, 65),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (0, 255, 0),
        2
    )

    cv2.putText(
        frame,
        f"Right -> Left: {summary['right_to_left']}",
        (10, 95),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (0, 165, 255),
        2
    )

    cv2.putText(
        frame,
        f"Total Crossings: {summary['total_crossings']}",
        (10, 125),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (255, 255, 255),
        2
    )

    return frame


def draw_dwell_information(frame, analyzed_objects, dwell_data):

    for item in analyzed_objects:

        track_id = item["id"]

        if track_id not in dwell_data:
            continue

        x = int(item["position"]["x"])
        y = int(item["position"]["y"])

        data = dwell_data[track_id]

        visible_time = data["total_visible_time"]
        zone_time = data["current_zone_time"]
        stationary_time = data["stationary_time"]

        cv2.putText(
            frame,
            f"Visible: {visible_time:.1f}s",
            (max(5, x - 60), min(frame.shape[0] - 10, y + 75)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (255, 255, 255),
            2
        )

        cv2.putText(
            frame,
            f"Zone Time: {zone_time:.1f}s",
            (max(5, x - 60), min(frame.shape[0] - 10, y + 95)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (0, 255, 255),
            2
        )

        if stationary_time > 0:

            cv2.putText(
                frame,
                f"Stopped: {stationary_time:.1f}s",
                (max(5, x - 60), min(frame.shape[0] - 10, y + 115)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.45,
                (0, 165, 255),
                2
            )

    return frame


def draw_anomaly_alerts(frame, anomalies):

    y_position = 155

    for anomaly in anomalies[:5]:

        message = anomaly["message"][:75]

        cv2.putText(
            frame,
            "ANOMALY ALERT:",
            (10, y_position),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (0, 0, 255),
            2
        )

        cv2.putText(
            frame,
            message,
            (10, y_position + 22),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (0, 0, 255),
            2
        )

        y_position += 48

    return frame


def main():

    print("\n===================================")
    print(" AI OBJECT INTELLIGENCE SYSTEM")
    print("===================================\n")

    video_path = "input/videos/video1.mp4.mp4"

    # Step 1: Validate video file
    if not ErrorHandler.validate_video(video_path):

        print("[ERROR] Video validation failed. Exiting program.")
        return

    # Step 2: Open video
    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():

        print("[ERROR] Unable to initialize video capture.")
        cap.release()
        return

    fps = cap.get(cv2.CAP_PROP_FPS)

    if fps <= 0:
        fps = 30

    print(f"[INFO] Video FPS: {fps}")

    # Shared state
    latest_objects = []
    described_ids = set()
    total_unique_ids = set()

    crossing_summary = {
        "left_to_right": 0,
        "right_to_left": 0,
        "total_crossings": 0
    }

    anomaly_counts = {}

    try:

        # Initialize modules
        tracker = ObjectTracker()

        # Phase 16: Color Detection
        color_detector = ColorDetector()

        motion_analyzer = MotionAnalyzer()

        speed_classifier = SpeedClassifier()

        behavior_analyzer = ObjectBehaviorAnalyzer(
            fps=fps,
            stopped_seconds=2,
            missing_frames=15
        )

        interaction_analyzer = ObjectInteractionAnalyzer(
            proximity_threshold=120,
            following_threshold=180
        )

        zone_analyzer = ZoneAnalyzer()

        line_analyzer = LineCrossingAnalyzer(
            line_position=0.5,
            threshold=10
        )

        dwell_analyzer = DwellTimeAnalyzer(
            long_stay_seconds=30
        )

        anomaly_detector = AnomalyDetector(
            fps=fps,
            max_speed=350,
            long_stop_duration=10,
            expected_direction=None
        )

        # Phase 14: Advanced Analytics
        advanced_analytics = AdvancedAnalytics()

        # Phase 16: AI Object Intelligence
        description_generator = ObjectDescriptionGenerator()
        vqa_engine = VisualQuestionAnswering()

        print("[INFO] Starting object intelligence analysis...\n")

        while True:

            ret, frame = cap.read()

            if not ret:
                print("[INFO] Video processing finished.")
                break

            # Step 1: Object Tracking
            tracked_objects = tracker.track(frame)

            # Step 1A: Object Color Detection
            for item in tracked_objects:

                color = color_detector.detect_color(
                    frame,
                    item["bounding_box"]
                )

                item["color"] = color
                item["dominant_color"] = color

            # Step 2: Motion Analysis
            analyzed_objects = motion_analyzer.analyze_motion(
                tracked_objects,
                fps
            )

            # Step 3: Speed Classification
            analyzed_objects = speed_classifier.analyze_objects(
                analyzed_objects
            )

            # Step 4: Behavior Analysis
            analyzed_objects, behavior_events = behavior_analyzer.analyze(
                analyzed_objects
            )

            # Step 5: Interaction Analysis
            interactions, interaction_events = interaction_analyzer.analyze(
                analyzed_objects
            )

            # Step 6: Zone Analysis
            zone_events, zone_occupancy, object_zones = zone_analyzer.analyze(
                analyzed_objects,
                frame.shape
            )

            # Step 6A: Add zone information
            for item in analyzed_objects:

                item["zone"] = object_zones.get(
                    item["id"],
                    "Unknown"
                )

            # Keep latest frame objects for VQA
            latest_objects = [
                dict(item) for item in analyzed_objects
            ]

            # Generate descriptions for newly observed tracks
            for item in analyzed_objects:

                track_id = item["id"]

                if track_id not in described_ids:

                    description = description_generator.describe_object(
                        item
                    )

                    print("\n[AI OBJECT DESCRIPTION]")
                    print(description)

                    described_ids.add(track_id)

            # Step 7: Line Crossing Analysis
            crossing_events, crossing_summary, line_x = line_analyzer.analyze(
                analyzed_objects,
                frame.shape[1]
            )

            # Step 8: Dwell Time Analysis
            dwell_events, dwell_data = dwell_analyzer.analyze(
                analyzed_objects,
                object_zones,
                fps
            )

            # Step 9: Anomaly Detection
            anomalies = anomaly_detector.analyze(
                analyzed_objects,
                zone_events
            )

            # Step 10: Update Advanced Analytics
            advanced_analytics.update(
                tracked_objects=analyzed_objects,
                object_zones=object_zones,
                anomalies=anomalies,
                interactions=interactions,
                crossing_summary=crossing_summary,
                dwell_data=dwell_data
            )

            # Update anomaly statistics
            for anomaly in anomalies:

                anomaly_type = anomaly["type"]

                anomaly_counts[anomaly_type] = (
                    anomaly_counts.get(anomaly_type, 0) + 1
                )

            # Store unique IDs and print object information
            for item in analyzed_objects:

                total_unique_ids.add(item["id"])

                print(
                    f'ID: {item["id"]} | '
                    f'Object: {item["object"]} | '
                    f'Color: {item.get("color", "Unknown")} | '
                    f'Direction: {item["direction"]} | '
                    f'Speed: {item["speed"]:.2f} px/s | '
                    f'Status: {item["motion_status"]} | '
                    f'Speed Category: {item["speed_category"]} | '
                    f'Behavior: {item["behavior"]} | '
                    f'Zone: {object_zones[item["id"]]}'
                )

            for event in behavior_events:
                print("[BEHAVIOR EVENT]", event)

            for event in interaction_events:
                print("[INTERACTION EVENT]", event)

            for event in zone_events:
                print("[ZONE EVENT]", event)

            for event in crossing_events:
                print("[LINE CROSSING EVENT]", event)

            for event in dwell_events:
                print("[DWELL TIME EVENT]", event)

            for anomaly in anomalies:
                print("[ANOMALY ALERT]", anomaly["message"])

            # Step 11: Draw tracking
            output = tracker.draw_tracking(
                frame,
                analyzed_objects
            )

            # Step 12: Draw movement trails
            output = draw_motion_trails(
                output,
                motion_analyzer.motion_history
            )

            # Step 13: Display motion, behavior and color
            for item in analyzed_objects:

                x = int(item["position"]["x"])
                y = int(item["position"]["y"])

                color_label = (
                    f'Color: {item.get("color", "Unknown")}'
                )

                motion_label = (
                    f'{item["direction"]} | '
                    f'{item["speed"]:.1f} px/s'
                )

                behavior_label = (
                    f'Behavior: {item["behavior"]}'
                )

                cv2.putText(
                    output,
                    color_label,
                    (x - 60, y + 15),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (255, 255, 255),
                    2
                )

                cv2.putText(
                    output,
                    motion_label,
                    (x - 60, y + 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (255, 255, 0),
                    2
                )

                cv2.putText(
                    output,
                    behavior_label,
                    (x - 60, y + 55),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 165, 255),
                    2
                )

            # Step 14: Display object interactions
            for interaction in interactions:

                id1 = interaction["object_1"]
                id2 = interaction["object_2"]

                distance = interaction["distance"]

                label = (
                    f'ID {id1}-{id2}: '
                    f'{", ".join(interaction["interaction"])} '
                    f'({distance:.0f}px)'
                )

                obj1 = next(
                    (
                        obj for obj in analyzed_objects
                        if obj["id"] == id1
                    ),
                    None
                )

                if obj1 is None:
                    continue

                x = int(obj1["position"]["x"])
                y = int(obj1["position"]["y"])

                cv2.putText(
                    output,
                    label,
                    (max(10, x - 100), max(20, y - 15)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.45,
                    (0, 255, 255),
                    2
                )

            # Step 15: Draw zones
            output = draw_zones(
                output,
                zone_analyzer,
                zone_occupancy
            )

            # Step 16: Draw counting line
            output = draw_line_crossing(
                output,
                line_x,
                crossing_summary
            )

            # Step 17: Display dwell time
            output = draw_dwell_information(
                output,
                analyzed_objects,
                dwell_data
            )

            # Step 18: Display anomaly alerts
            output = draw_anomaly_alerts(
                output,
                anomalies
            )

            # Step 19: Display video
            cv2.imshow(
                "AOIVS - Advanced Object Intelligence",
                output
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):

                print("[INFO] Processing stopped by user.")
                break

    except KeyboardInterrupt:

        print("\n[WARNING] Processing interrupted by user.")

    except Exception as error:

        print(
            f"\n[ERROR] Unexpected processing error: {error}"
        )

    finally:

        # Always release resources
        cap.release()
        cv2.destroyAllWindows()

        print("[INFO] Video resources released.")

    # Phase 16: Interactive Visual Question Answering
    if "vqa_engine" in locals():

        print("\n===================================")
        print(" AOIVS - VISUAL QUESTION ANSWERING")
        print("===================================")

        print(
            "Ask questions about objects in the last processed frame."
        )

        print("Type 'exit' to finish.\n")

        while True:

            try:
                question = input("Ask AOIVS: ").strip()

            except (EOFError, KeyboardInterrupt):

                print("\n[INFO] VQA session ended.")
                break

            if question.lower() in ["exit", "quit"]:

                print("[INFO] VQA session ended.")
                break

            answer = vqa_engine.answer_question(
                question,
                latest_objects
            )

            print("\n[AOIVS ANSWER]")
            print(answer)

    # Tracking summary
    print("\n========== TRACKING SUMMARY ==========")

    print(
        "Total Unique Objects:",
        len(total_unique_ids)
    )

    print("\n========== LINE CROSSING SUMMARY ==========")

    print(
        "Left to Right:",
        crossing_summary["left_to_right"]
    )

    print(
        "Right to Left:",
        crossing_summary["right_to_left"]
    )

    print(
        "Total Crossings:",
        crossing_summary["total_crossings"]
    )

    # Dwell Time Report
    print("\n========== DWELL TIME REPORT ==========")

    try:

        if "dwell_analyzer" in locals():

            dwell_report = dwell_analyzer.generate_report(fps)

            for track_id, data in dwell_report.items():

                print(
                    f'ID: {track_id} | '
                    f'Object: {data["object"]} | '
                    f'Total Visible Time: '
                    f'{data["total_visible_time"]:.2f}s'
                )

                for zone, seconds in data["zone_dwell"].items():

                    print(
                        f'    {zone}: {seconds:.2f} seconds'
                    )

    except Exception as error:

        print(
            f"[WARNING] Unable to generate dwell report: {error}"
        )

    # Anomaly Summary
    print("\n========== ANOMALY DETECTION SUMMARY ==========")

    if anomaly_counts:

        for anomaly_type, count in anomaly_counts.items():

            print(f"{anomaly_type}: {count}")

    else:

        print("No anomalies detected.")

    # Phase 14: Generate Advanced Analytics Report
    print("\n[INFO] Generating advanced analytics report...")

    try:

        if "advanced_analytics" not in locals():

            print(
                "[WARNING] Advanced analytics was not initialized."
            )

        else:

            analytics_report = advanced_analytics.print_report()

            report_folder = Path("output/reports")
            report_folder.mkdir(parents=True, exist_ok=True)

            report_path = (
                report_folder / "advanced_analytics.json"
            )

            with open(
                report_path,
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    analytics_report,
                    file,
                    indent=4
                )

            print(
                f"\n[SUCCESS] Advanced analytics report saved: "
                f"{report_path}"
            )

    except Exception as error:

        print(
            f"[ERROR] Unable to save analytics report: {error}"
        )

    print("\n[INFO] Motion analysis completed.")
    print("[INFO] Speed classification completed.")
    print("[INFO] Object behavior analysis completed.")
    print("[INFO] Object interaction analysis completed.")
    print("[INFO] Zone detection completed.")
    print("[INFO] Line crossing analysis completed.")
    print("[INFO] Dwell time analysis completed.")
    print("[INFO] Anomaly detection completed.")
    print("[INFO] Color detection completed.")
    print("[INFO] Advanced analytics completed.")


if __name__ == "__main__":
    main()
