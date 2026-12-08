import cv2
import numpy as np


class ColorDetector:

    def __init__(self):
        """Initialize color detection engine."""

        self.colors = {
            "Red": [(0, 10), (170, 180)],
            "Orange": [(11, 25)],
            "Yellow": [(26, 35)],
            "Green": [(36, 85)],
            "Blue": [(86, 130)],
            "Purple": [(131, 160)],
            "Pink": [(161, 169)]
        }

        print("[INFO] Color detection engine initialized.")

    def detect_color(self, image, bounding_box):

        """Detect dominant color inside an object's bounding box."""

        x1 = bounding_box["x1"]
        y1 = bounding_box["y1"]
        x2 = bounding_box["x2"]
        y2 = bounding_box["y2"]

        height, width = image.shape[:2]

        # Keep coordinates within image boundaries
        x1 = max(0, min(x1, width))
        x2 = max(0, min(x2, width))
        y1 = max(0, min(y1, height))
        y2 = max(0, min(y2, height))

        roi = image[y1:y2, x1:x2]

        if roi.size == 0:
            return "Unknown"

        # Convert image to HSV
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)

        h, s, v = cv2.split(hsv)

        # Ignore very dark or low-saturation pixels
        valid_pixels = (v > 40) & (s > 40)

        if not np.any(valid_pixels):
            return self.detect_neutral_color(s, v)

        hue_values = h[valid_pixels]

        color_counts = {}

        for color_name, ranges in self.colors.items():

            count = 0

            for lower, upper in ranges:
                count += np.sum(
                    (hue_values >= lower) &
                    (hue_values <= upper)
                )

            color_counts[color_name] = count

        dominant_color = max(
            color_counts,
            key=color_counts.get
        )

        return dominant_color

    def detect_neutral_color(self, saturation, brightness):

        """Identify black, white and gray."""

        average_saturation = np.mean(saturation)
        average_brightness = np.mean(brightness)

        if average_brightness < 60:
            return "Black"

        if average_saturation < 40:
            if average_brightness > 180:
                return "White"

            return "Gray"

        return "Unknown"