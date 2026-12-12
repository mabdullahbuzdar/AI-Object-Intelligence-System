class ObjectDescriptionGenerator:

    def __init__(self):

        self.descriptions_generated = 0

        print("[INFO] Object description generator initialized.")

    def describe_object(self, item):

        object_name = item.get("object", "Unknown")

        track_id = item.get("id", "Unknown")

        confidence = item.get("confidence")

        color = item.get(
            "color",
            item.get("dominant_color", "Unknown")
        )

        direction = item.get("direction", "Unknown")

        behavior = item.get("behavior", "Unknown")

        motion_status = item.get("motion_status", "Unknown")

        speed = item.get("speed")

        speed_kmh = item.get("speed_kmh")

        zone = item.get("zone", "Unknown")

        position = item.get("position", {})

        bounding_box = item.get("bounding_box", {})

        # Build description
        description = []

        description.append(
            f"Object ID {track_id} is identified as a {object_name}."
        )

        # Confidence
        if confidence is not None:

            description.append(
                f"Detection confidence is {confidence:.1f}%."
            )

        # Color
        if color and color != "Unknown":

            description.append(
                f"The detected color is {color}."
            )

        # Movement
        if direction and direction != "Unknown":

            description.append(
                f"It is moving in the {direction} direction."
            )

        # Motion status
        if motion_status and motion_status != "Unknown":

            description.append(
                f"Current motion status is {motion_status}."
            )

        # Speed
        if speed_kmh is not None:

            description.append(
                f"Its estimated speed is {speed_kmh:.2f} km/h."
            )

        elif speed is not None:

            description.append(
                f"Its image-plane speed is {speed:.2f} pixels per second."
            )

        # Behavior
        if behavior and behavior != "Unknown":

            description.append(
                f"Observed behavior: {behavior}."
            )

        # Zone
        if zone and zone != "Unknown":

            description.append(
                f"It is currently located in {zone}."
            )

        # Position
        if position:

            x = position.get("x")

            y = position.get("y")

            if x is not None and y is not None:

                description.append(
                    f"Image position: X={x}, Y={y}."
                )

        # Bounding box
        if bounding_box:

            width = (
                bounding_box.get("x2", 0)
                - bounding_box.get("x1", 0)
            )

            height = (
                bounding_box.get("y2", 0)
                - bounding_box.get("y1", 0)
            )

            if width > 0 and height > 0:

                description.append(
                    f"Bounding-box dimensions: "
                    f"{width}x{height} pixels."
                )

        self.descriptions_generated += 1

        return " ".join(description)

    def describe_objects(self, tracked_objects):

        descriptions = []

        for item in tracked_objects:

            description = self.describe_object(item)

            descriptions.append({
                "id": item.get("id"),
                "object": item.get("object", "Unknown"),
                "description": description
            })

        return descriptions

    def get_summary(self):

        return {
            "descriptions_generated": self.descriptions_generated
        }