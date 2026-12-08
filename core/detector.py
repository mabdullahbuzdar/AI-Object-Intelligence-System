import cv2
from ultralytics import YOLO
from collections import Counter


class ObjectDetector:

    def __init__(self, model_path="yolo11n.pt", confidence=0.40):

        """
        Initialize the YOLO object detection model.

        Args:
            model_path: Path to YOLO model weights.
            confidence: Minimum confidence threshold.
        """

        self.model = YOLO(model_path)
        self.confidence = confidence

        print("[INFO] YOLO model loaded successfully.")

    def detect(self, image):

        """
        Detect objects in an image.

        Args:
            image: Input image in OpenCV format.

        Returns:
            Structured detection results.
        """

        if image is None:
            raise ValueError("Invalid image provided.")

        results = self.model.predict(
            source=image,
            conf=self.confidence,
            device="cpu",
            verbose=False
        )

        detections = []

        for result in results:

            for box in result.boxes:

                # Bounding box coordinates
                x1, y1, x2, y2 = map(
                    int, box.xyxy[0].tolist()
                )

                # Class information
                class_id = int(box.cls[0])
                confidence = float(box.conf[0])

                object_name = self.model.names[class_id]

                # Create detection record
                detection = {

                    "object": object_name,
                    "class_id": class_id,

                    "confidence": round(
                        confidence * 100, 2
                    ),

                    "bounding_box": {
                        "x1": x1,
                        "y1": y1,
                        "x2": x2,
                        "y2": y2
                    },

                    "width": x2 - x1,
                    "height": y2 - y1

                }

                detections.append(detection)

        return detections

    def count_objects(self, detections):

        """
        Count detected objects by category.
        """

        object_counts = Counter(
            item["object"] for item in detections
        )

        return dict(object_counts)

    def annotate_image(self, image, detections):

        """
        Draw bounding boxes, object names, confidence
        and detected colors on the image.
        """

        output = image.copy()

        for item in detections:

            box = item["bounding_box"]

            x1 = box["x1"]
            y1 = box["y1"]
            x2 = box["x2"]
            y2 = box["y2"]

            # Object information
            object_name = item["object"]
            confidence = item["confidence"]

            # Get detected color
            color = item.get("color", "Unknown")

            # Create annotation label
            label = (
                f'{color} {object_name} '
                f'{confidence}%'
            )

            # Draw bounding box
            cv2.rectangle(
                output,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                2
            )

            # Draw object label
            cv2.putText(
                output,
                label,
                (x1, max(y1 - 10, 20)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

        return output