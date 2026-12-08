from features.speed_classifier import SpeedClassifier


def main():

    classifier = SpeedClassifier()

    test_objects = [
        {"id": 1, "object": "car", "speed": 25},
        {"id": 2, "object": "bus", "speed": 100},
        {"id": 3, "object": "truck", "speed": 200},
        {"id": 4, "object": "person", "speed": 40},
        {"id": 5, "object": "car", "speed": 180}
    ]

    analyzed = classifier.analyze_objects(test_objects)

    print("\n========== SPEED CLASSIFICATION ==========")

    for item in analyzed:

        print(
            f'ID: {item["id"]} | '
            f'Object: {item["object"]} | '
            f'Speed: {item["speed"]} px/s | '
            f'Category: {item["speed_category"]}'
        )

    summary = classifier.generate_summary(analyzed)

    print("\n========== SPEED SUMMARY ==========")

    for category, count in summary.items():

        print(f"{category}: {count}")


if __name__ == "__main__":
    main()
