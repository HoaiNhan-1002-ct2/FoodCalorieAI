from pathlib import Path
import csv


PROJECT_ROOT = Path(__file__).resolve().parent.parent

NUTRITION_FILE = (
    PROJECT_ROOT
    / "data"
    / "nutrition.csv"
)


class NutritionService:

    def __init__(self, csv_path=NUTRITION_FILE):
        self.csv_path = Path(csv_path)
        self.nutrition_data = {}

        self._load_data()

    def _load_data(self):

        if not self.csv_path.exists():
            raise FileNotFoundError(
                f"Nutrition file not found: {self.csv_path}"
            )

        with open(
            self.csv_path,
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            reader = csv.DictReader(file)

            for row in reader:

                food_name = row["food_name"].strip().lower()

                self.nutrition_data[food_name] = {
                    "calories_per_100g": float(
                        row["calories_per_100g"]
                    ),
                    "protein_per_100g": float(
                        row["protein_per_100g"]
                    ),
                    "carbs_per_100g": float(
                        row["carbs_per_100g"]
                    ),
                    "fat_per_100g": float(
                        row["fat_per_100g"]
                    ),
                }

    def get_nutrition_per_100g(self, food_name):

        food_name = food_name.strip().lower()

        return self.nutrition_data.get(food_name)

    def calculate(self, food_name, weight_g):

        if weight_g <= 0:
            raise ValueError(
                "Weight must be greater than 0."
            )

        nutrition = self.get_nutrition_per_100g(
            food_name
        )

        if nutrition is None:
            raise ValueError(
                f"Nutrition data not found for: {food_name}"
            )

        factor = weight_g / 100.0

        return {
            "food_name": food_name,
            "weight_g": round(weight_g, 2),

            "calories": round(
                nutrition["calories_per_100g"]
                * factor,
                2
            ),

            "protein_g": round(
                nutrition["protein_per_100g"]
                * factor,
                2
            ),

            "carbs_g": round(
                nutrition["carbs_per_100g"]
                * factor,
                2
            ),

            "fat_g": round(
                nutrition["fat_per_100g"]
                * factor,
                2
            ),
        }


if __name__ == "__main__":

    service = NutritionService()

    print(
        service.get_nutrition_per_100g("rice")
    )