import cv2
import json

from core.detector import ObjectDetector
from features.color_detection import ColorDetector
from features.object_counting import ObjectCounter


def main():

    print("\n===================================")
    print(" AI OBJECT INTELLIGENCE SYSTEM")
    print("===================================\n")

    # Initialize object detector
    detector = ObjectDetector(
        model_path="yolo11n.pt",
        confidence=0.40
    )

    # Initialize color detector
    color_detector = ColorDetector()

    # Initialize object counter
    object_counter = ObjectCounter()

    # Load input image
    image_path = "input/images/test.jpg"

    image = cv2.imread(image_path)

    if image is None:
        print("[ERROR] Unable to load image.")
        return

    # Perform object detection
    print("\n[INFO] Detecting objects...\n")

    detections = detector.detect(image)

    # Perform color detection
    print("[INFO] Detecting object colors...\n")

    for item in detections:

        color = color_detector.detect_color(
            image,
            item["bounding_box"]
        )

        item["color"] = color

    # Display individual detection results
    print("\n========== DETECTION RESULTS ==========\n")

    for index, item in enumerate(detections, start=1):

        print(f"Object #{index}")
        print(f"Name: {item['object']}")
        print(f"Color: {item['color']}")
        print(f"Confidence: {item['confidence']}%")
        print(f"Bounding Box: {item['bounding_box']}")
        print(f"Width: {item['width']}")
        print(f"Height: {item['height']}")
        print("-----------------------------------")

    # Generate statistical analysis
    analysis_report = object_counter.generate_report(detections)

    # Display advanced object statistics
    print("\n========== ADVANCED OBJECT ANALYSIS ==========")

    print("\nTotal Objects:")
    print(analysis_report["total_objects"])

    print("\nObjects by Category:")

    for name, count in analysis_report["objects_by_category"].items():
        print(f"{name}: {count}")

    print("\nObjects by Color:")

    for color, count in analysis_report["objects_by_color"].items():
        print(f"{color}: {count}")

    print("\nAverage Confidence:")
    print(f'{analysis_report["average_confidence"]}%')

    print("\nObject Percentages:")

    for name, percentage in analysis_report["object_percentages"].items():
        print(f"{name}: {percentage}%")

    # Annotate image
    output_image = detector.annotate_image(
        image,
        detections
    )

    # Save annotated image
    output_path = "output/detected_images/result.jpg"

    image_saved = cv2.imwrite(output_path, output_image)

    if image_saved:
        print("\n[INFO] Annotated image saved.")
    else:
        print("\n[ERROR] Unable to save annotated image.")

    # Export detection information
    with open("output/reports/detection.json", "w") as file:

        json.dump(
            detections,
            file,
            indent=4
        )

    # Export statistical analysis
    with open("output/reports/analysis.json", "w") as file:

        json.dump(
            analysis_report,
            file,
            indent=4
        )

    print("[INFO] Detection report exported.")
    print("[INFO] Statistical analysis exported.")

    # Display image
    cv2.imshow("AOIVS - Object Detection", output_image)

    cv2.waitKey(0)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()