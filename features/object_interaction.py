import math
from collections import defaultdict


class ObjectInteractionAnalyzer:

    def __init__(
        self,
        proximity_threshold=120,
        following_threshold=180,
        history_limit=10
    ):

        self.proximity_threshold = proximity_threshold
        self.following_threshold = following_threshold
        self.history_limit = history_limit

        self.pair_history = defaultdict(list)

        self.previous_interactions = set()

        self.vehicle_classes = {
            "car",
            "truck",
            "bus",
            "motorcycle"
        }

        print("[INFO] Object interaction analyzer initialized.")

    def calculate_distance(self, obj1, obj2):

        x1 = obj1["position"]["x"]
        y1 = obj1["position"]["y"]

        x2 = obj2["position"]["x"]
        y2 = obj2["position"]["y"]

        return math.sqrt(
            (x2 - x1) ** 2 +
            (y2 - y1) ** 2
        )

    def same_direction(self, obj1, obj2):

        direction1 = obj1.get("direction", "Unknown")
        direction2 = obj2.get("direction", "Unknown")

        return (
            direction1 == direction2
            and direction1 not in {
                "Unknown",
                "Initializing",
                "Stationary"
            }
        )

    def is_following(self, obj1, obj2, distance):

        if (
            obj1["object"] not in self.vehicle_classes
            or obj2["object"] not in self.vehicle_classes
        ):
            return False

        if distance > self.following_threshold:
            return False

        if not self.same_direction(obj1, obj2):
            return False

        x1 = obj1["position"]["x"]
        y1 = obj1["position"]["y"]

        x2 = obj2["position"]["x"]
        y2 = obj2["position"]["y"]

        direction = obj1.get("direction")

        # Check whether the second vehicle is behind the first.
        if direction == "Moving Right":
            return x2 < x1

        elif direction == "Moving Left":
            return x2 > x1

        elif direction == "Moving Down":
            return y2 < y1

        elif direction == "Moving Up":
            return y2 > y1

        return False

    def analyze(self, tracked_objects):

        interactions = []
        events = []

        current_pairs = set()

        # Compare every pair of detected objects.
        for i in range(len(tracked_objects)):

            for j in range(i + 1, len(tracked_objects)):

                obj1 = tracked_objects[i]
                obj2 = tracked_objects[j]

                id1 = obj1["id"]
                id2 = obj2["id"]

                pair_key = tuple(sorted((id1, id2)))

                current_pairs.add(pair_key)

                distance = self.calculate_distance(
                    obj1,
                    obj2
                )

                history = self.pair_history[pair_key]

                history.append(distance)

                if len(history) > self.history_limit:
                    history.pop(0)

                interaction_types = []

                # 1. Proximity Detection
                if distance <= self.proximity_threshold:

                    interaction_types.append("Nearby")

                # 2. Approaching / Moving Away Detection
                if len(history) >= 2:

                    previous_distance = history[-2]

                    distance_change = (
                        previous_distance - distance
                    )

                    if distance_change > 2:

                        interaction_types.append("Approaching")

                    elif distance_change < -2:

                        interaction_types.append("Moving Away")

                # 3. Vehicle Following Detection
                if self.is_following(
                    obj1,
                    obj2,
                    distance
                ):

                    interaction_types.append("Vehicle Following")

                # 4. Moving Together Detection
                if (
                    distance <= self.proximity_threshold
                    and self.same_direction(obj1, obj2)
                ):

                    interaction_types.append("Moving Together")

                # Store detected interactions.
                if interaction_types:

                    interaction = {

                        "object_1": id1,
                        "object_2": id2,

                        "distance": round(distance, 2),

                        "interaction": interaction_types

                    }

                    interactions.append(interaction)

                    # Generate event only when a new interaction starts.
                    for interaction_type in interaction_types:

                        event_key = (
                            pair_key,
                            interaction_type
                        )

                        if event_key not in self.previous_interactions:

                            events.append(
                                f"{interaction_type}: "
                                f"ID {id1} and ID {id2}"
                            )

        # Update active interactions.
        new_active_interactions = set()

        for interaction in interactions:

            pair_key = tuple(sorted((
                interaction["object_1"],
                interaction["object_2"]
            )))

            for interaction_type in interaction["interaction"]:

                new_active_interactions.add(
                    (pair_key, interaction_type)
                )

        self.previous_interactions = new_active_interactions

        # Remove old pair histories when objects disappear.
        for pair_key in list(self.pair_history.keys()):

            if pair_key not in current_pairs:

                del self.pair_history[pair_key]

        return interactions, events