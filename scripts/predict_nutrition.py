"""Legacy CLI demo with manually entered grams.
The web application uses automatic weight estimation instead.
"""

from pathlib import Path

from ultralytics import YOLO

from nutrition_service import NutritionService


PROJECT_ROOT = Path(__file__).resolve().parent.parent

MODEL_PATH = (
    PROJECT_ROOT
    / "models"
    / "foodcalorie_yolo26n_50classes_best.pt"
)


class FoodCaloriePredictor:

    def __init__(self):

        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"YOLO model not found: {MODEL_PATH}"
            )

        print("Loading YOLO model...")

        self.model = YOLO(
            str(MODEL_PATH)
        )

        self.nutrition_service = (
            NutritionService()
        )

    def detect_food(self, image_path):

        results = self.model.predict(
            source=str(image_path),
            conf=0.10,
            verbose=False
        )

        detections = []

        for result in results:

            for box in result.boxes:

                class_id = int(
                    box.cls[0]
                )

                confidence = float(
                    box.conf[0]
                )

                food_name = (
                    self.model.names[
                        class_id
                    ]
                )

                x1, y1, x2, y2 = (
                    box.xyxy[0]
                    .cpu()
                    .tolist()
                )

                detections.append({
                    "class_id": class_id,
                    "food_name": food_name,
                    "confidence": confidence,
                    "bbox": [
                        round(x1, 2),
                        round(y1, 2),
                        round(x2, 2),
                        round(y2, 2)
                    ]
                })

        return detections


def main():

    print("=" * 70)
    print(
        "FOOD CALORIE AI - "
        "YOLO + NUTRITION"
    )
    print("=" * 70)

    predictor = FoodCaloriePredictor()

    print()

    image_input = input(
        "Image path: "
    ).strip().strip('"')

    image_path = Path(image_input)

    if not image_path.exists():

        print(
            f"Image not found: "
            f"{image_path}"
        )

        return

    print()
    print("Detecting food...")

    detections = predictor.detect_food(
        image_path
    )

    if not detections:

        print("No food detected.")
        return

    print()
    print(
        f"Detected {len(detections)} "
        f"food item(s)."
    )

    print("=" * 70)

    total_calories = 0
    total_protein = 0
    total_carbs = 0
    total_fat = 0

    for index, detection in enumerate(
        detections,
        start=1
    ):

        food_name = detection[
            "food_name"
        ]

        confidence = detection[
            "confidence"
        ]

        print()
        print(
            f"[{index}] {food_name}"
        )

        print(
            f"Confidence : "
            f"{confidence * 100:.2f}%"
        )

        print(
            f"BBox       : "
            f"{detection['bbox']}"
        )

        nutrition = (
            predictor
            .nutrition_service
            .get_nutrition_per_100g(
                food_name
            )
        )

        if nutrition is None:

            print(
                "Nutrition data "
                "not found."
            )

            continue

        while True:

            try:

                weight_g = float(
                    input(
                        "Weight (g) : "
                    )
                )

                if weight_g <= 0:
                    print(
                        "Weight must "
                        "be > 0."
                    )
                    continue

                break

            except ValueError:

                print(
                    "Please enter "
                    "a number."
                )

        result = (
            predictor
            .nutrition_service
            .calculate(
                food_name,
                weight_g
            )
        )

        print(
            f"Calories   : "
            f"{result['calories']} kcal"
        )

        print(
            f"Protein    : "
            f"{result['protein_g']} g"
        )

        print(
            f"Carbs      : "
            f"{result['carbs_g']} g"
        )

        print(
            f"Fat        : "
            f"{result['fat_g']} g"
        )

        total_calories += (
            result["calories"]
        )

        total_protein += (
            result["protein_g"]
        )

        total_carbs += (
            result["carbs_g"]
        )

        total_fat += (
            result["fat_g"]
        )

    print()
    print("=" * 70)
    print("TOTAL NUTRITION")
    print("=" * 70)

    print(
        f"Calories : "
        f"{round(total_calories, 2)} kcal"
    )

    print(
        f"Protein  : "
        f"{round(total_protein, 2)} g"
    )

    print(
        f"Carbs    : "
        f"{round(total_carbs, 2)} g"
    )

    print(
        f"Fat      : "
        f"{round(total_fat, 2)} g"
    )

    print("=" * 70)


if __name__ == "__main__":
    main()
