import cv2
import numpy as np


class ColorDetector:

    def __init__(self):

        self.colors = {
            "Red": [(0, 10), (170, 179)],
            "Orange": [(11, 25)],
            "Yellow": [(26, 35)],
            "Green": [(36, 85)],
            "Blue": [(86, 130)],
            "Purple": [(131, 160)],
            "Pink": [(161, 169)]
        }

        self.min_color_ratio = 0.35
        self.min_valid_pixels = 10

        print("[INFO] Improved color detection engine initialized.")

    def detect_color(self, image, bounding_box):

        """Detect dominant color inside an object's bounding box."""

        if image is None or image.size == 0:
            return "Unknown"

        try:
            height, width = image.shape[:2]

            # Convert coordinates to integers
            x1 = int(bounding_box["x1"])
            y1 = int(bounding_box["y1"])
            x2 = int(bounding_box["x2"])
            y2 = int(bounding_box["y2"])

            # Keep coordinates inside image boundaries
            x1 = max(0, min(x1, width))
            x2 = max(0, min(x2, width))
            y1 = max(0, min(y1, height))
            y2 = max(0, min(y2, height))

            if x2 <= x1 or y2 <= y1:
                return "Unknown"

            roi = image[y1:y2, x1:x2]

            if roi.size == 0:
                return "Unknown"

            # Remove some boundary pixels to reduce background influence
            roi_height, roi_width = roi.shape[:2]

            if roi_height > 10 and roi_width > 10:

                margin_x = int(roi_width * 0.10)
                margin_y = int(roi_height * 0.10)

                roi = roi[
                    margin_y:roi_height - margin_y,
                    margin_x:roi_width - margin_x
                ]

            if roi.size == 0:
                return "Unknown"

            # Convert BGR to HSV
            hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)

            h, s, v = cv2.split(hsv)

            total_pixels = h.size

            # Identify sufficiently saturated and visible pixels
            valid_pixels = (s > 50) & (v > 45)

            valid_count = np.count_nonzero(valid_pixels)

            # Mostly neutral colors
            if valid_count < self.min_valid_pixels:

                return self.detect_neutral_color(s, v)

            hue_values = h[valid_pixels]

            color_counts = {}

            for color_name, ranges in self.colors.items():

                count = 0

                for lower, upper in ranges:

                    count += np.count_nonzero(
                        (hue_values >= lower) &
                        (hue_values <= upper)
                    )

                color_counts[color_name] = count

            dominant_color = max(
                color_counts,
                key=color_counts.get
            )

            dominant_count = color_counts[dominant_color]

            # Check confidence in dominant color
            color_ratio = dominant_count / valid_count

            # Reject unreliable color predictions
            if color_ratio < self.min_color_ratio:
                return "Unknown"

            # Reject small colored regions in mostly neutral objects
            if valid_count / total_pixels < 0.15:
                return self.detect_neutral_color(s, v)

            return dominant_color

        except (KeyError, TypeError, ValueError, IndexError, cv2.error):
            return "Unknown"

    def detect_neutral_color(self, saturation, brightness):

        """Identify black, white and gray."""

        average_saturation = np.median(saturation)
        average_brightness = np.median(brightness)

        if average_brightness < 60:
            return "Black"

        if average_brightness > 180 and average_saturation < 45:
            return "White"

        if average_saturation < 45:
            return "Gray"

        return "Unknown"