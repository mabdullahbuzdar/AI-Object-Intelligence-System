class VisualQuestionAnswering:

    def __init__(self):

        self.questions_answered = 0

        print("[INFO] Visual Question Answering engine initialized.")

    def answer_question(self, question, tracked_objects):

        """
        Answer questions using detected and tracked object information.
        """

        if not isinstance(question, str) or not question.strip():

            return "Please provide a valid question."

        if not isinstance(tracked_objects, (list, tuple)):

            return "Invalid object data provided."

        question = question.lower().strip()

        objects = list(tracked_objects)

        self.questions_answered += 1

        # 1. Count all detected objects
        if any(word in question for word in [
            "how many objects",
            "total objects",
            "number of objects"
        ]):

            return f"There are {len(objects)} tracked objects."

        # 2. Count specific object types
        object_types = [
            "car",
            "truck",
            "bus",
            "motorcycle",
            "bicycle",
            "person",
            "train",
            "airplane",
            "boat"
        ]

        for object_type in object_types:

            if object_type in question and any(
                word in question for word in [
                    "how many",
                    "count",
                    "number"
                ]
            ):

                count = sum(
                    1 for obj in objects
                    if obj.get("object", "").lower() == object_type
                )

                return f"There are {count} {object_type}(s)."

        # 3. Find stationary objects
        if any(word in question for word in [
            "stationary",
            "not moving",
            "standing still"
        ]):

            stationary = [
                obj for obj in objects
                if obj.get("motion_status") == "Stationary"
                or obj.get("behavior") in [
                    "Stationary",
                    "Stopped",
                    "Long Stationary"
                ]
            ]

            if not stationary:

                return "No stationary objects were found."

            names = [
                f"{obj.get('object', 'Unknown')} "
                f"(ID {obj.get('id', 'Unknown')})"
                for obj in stationary
            ]

            return (
                f"{len(stationary)} stationary object(s): "
                + ", ".join(names)
            )

        # 4. Find moving objects
        if "moving" in question:

            moving = [
                obj for obj in objects
                if obj.get("motion_status") == "Moving"
            ]

            if not moving:

                return "No moving objects were found."

            names = [
                f"{obj.get('object', 'Unknown')} "
                f"(ID {obj.get('id', 'Unknown')})"
                for obj in moving
            ]

            return (
                f"{len(moving)} moving object(s): "
                + ", ".join(names)
            )

        # 5. Find the fastest object
        if any(word in question for word in [
            "fastest",
            "highest speed",
            "maximum speed"
        ]):

            valid_objects = [
                obj for obj in objects
                if isinstance(obj.get("speed"), (int, float))
            ]

            if not valid_objects:

                return "Speed information is not available."

            fastest = max(
                valid_objects,
                key=lambda obj: obj["speed"]
            )

            return (
                f"The fastest object is "
                f"{fastest.get('object', 'Unknown')} "
                f"(ID {fastest.get('id', 'Unknown')}) "
                f"with a speed of {fastest['speed']:.2f} pixels/second."
            )

        # 6. Find objects in restricted zones
        if "restricted" in question:

            restricted = [
                obj for obj in objects
                if obj.get("zone") == "Restricted Zone"
                or obj.get("in_restricted_zone") is True
            ]

            if not restricted:

                return "No objects were identified in the restricted zone."

            names = [
                f"{obj.get('object', 'Unknown')} "
                f"(ID {obj.get('id', 'Unknown')})"
                for obj in restricted
            ]

            return (
                f"{len(restricted)} object(s) in the restricted zone: "
                + ", ".join(names)
            )

        # 7. Find objects by color
        colors = [
            "red",
            "blue",
            "green",
            "black",
            "white",
            "yellow",
            "orange",
            "gray",
            "grey"
        ]

        if "color" in question or "colour" in question:

            for color in colors:

                if color in question:

                    matching = [
                        obj for obj in objects
                        if color in str(
                            obj.get(
                                "color",
                                obj.get("dominant_color", "")
                            )
                        ).lower()
                    ]

                    if not matching:

                        return f"No objects with detected color {color} were found."

                    names = [
                        f"{obj.get('object', 'Unknown')} "
                        f"(ID {obj.get('id', 'Unknown')})"
                        for obj in matching
                    ]

                    return (
                        f"Found {len(matching)} object(s) "
                        f"with color {color}: "
                        + ", ".join(names)
                    )

            return "Color information is not available for this question."

        # 8. Find objects by zone
        for zone in ["zone a", "zone b", "zone c"]:

            if zone in question:

                matching = [
                    obj for obj in objects
                    if str(obj.get("zone", "")).lower() == zone
                ]

                if not matching:

                    return f"No objects were found in {zone.upper()}."

                names = [
                    f"{obj.get('object', 'Unknown')} "
                    f"(ID {obj.get('id', 'Unknown')})"
                    for obj in matching
                ]

                return (
                    f"{len(matching)} object(s) in {zone.upper()}: "
                    + ", ".join(names)
                )

        # 9. Find objects by behavior
        behaviors = [
            "u-turn",
            "sudden stop",
            "rapid acceleration",
            "direction changed",
            "long stationary",
            "stopped"
        ]

        for behavior in behaviors:

            if behavior in question:

                matching = [
                    obj for obj in objects
                    if behavior in str(
                        obj.get("behavior", "")
                    ).lower()
                ]

                if not matching:

                    return f"No objects with behavior '{behavior}' were found."

                names = [
                    f"{obj.get('object', 'Unknown')} "
                    f"(ID {obj.get('id', 'Unknown')})"
                    for obj in matching
                ]

                return (
                    f"Found {len(matching)} object(s) "
                    f"with behavior '{behavior}': "
                    + ", ".join(names)
                )

        # 10. Object information by ID
        if "id" in question:

            import re

            match = re.search(r"\bid\s*(\d+)\b", question)

            if match:

                track_id = int(match.group(1))

                for obj in objects:

                    if obj.get("id") == track_id:

                        return (
                            f"Object ID: {track_id}\n"
                            f"Type: {obj.get('object', 'Unknown')}\n"
                            f"Color: {obj.get('color', 'Unknown')}\n"
                            f"Direction: {obj.get('direction', 'Unknown')}\n"
                            f"Speed: {obj.get('speed', 'Unknown')} px/s\n"
                            f"Behavior: {obj.get('behavior', 'Unknown')}\n"
                            f"Zone: {obj.get('zone', 'Unknown')}"
                        )

                return f"Object ID {track_id} was not found."

        # 11. General object information
        if any(word in question for word in [
            "what objects",
            "which objects",
            "list objects"
        ]):

            if not objects:

                return "No objects are currently detected."

            names = [
                f"{obj.get('object', 'Unknown')} "
                f"(ID {obj.get('id', 'Unknown')})"
                for obj in objects
            ]

            return (
                f"Currently detected objects: "
                + ", ".join(names)
            )

        # 12. Unsupported question
        return (
            "I could not understand that question. "
            "Try asking about object counts, movement, "
            "speed, colors, behaviors, zones, or object IDs."
        )

    def get_summary(self):

        return {
            "questions_answered": self.questions_answered
        }