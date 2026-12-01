"""Legacy USDA nutrition builder for 20 classes.
Research reference only. Does not overwrite the production nutrition.csv.
"""

from pathlib import Path
import csv
import os
import time
import requests
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("USDA_API_KEY")

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "nutrition_legacy_20classes.csv"
)

FOOD_DETAIL_URL = (
    "https://api.nal.usda.gov/fdc/v1/food"
)


# Các record USDA đã kiểm tra
FOOD_DATABASE = {
    "rice": 2708408,

    "pork cutlet on rice": 2706515,

    "beef curry": 2706388,

    "sushi": 2708959,

    "fried rice": 2708952,

    "toast": 2707599,

    "hamburger": 2706920,

    "pizza": 2708618,

    "sandwiches": 2706880,

    "udon noodle": 2708352,

    "soba noodle": 168907,

    "ramen noodle": 2709153,

    "spaghetti": 2708357,

    "jiaozi": 2708708,

    "fried chicken": 2705973,

    "steak": 2705824,

    "egg sunny-side up": 2707155,

    "green salad": 2709792,

    "beef bowl": 2706489,

    "french fries": 2709456,
}


def get_food_detail(fdc_id):

    if not API_KEY:
        raise ValueError(
            "USDA_API_KEY not found in .env"
        )

    url = f"{FOOD_DETAIL_URL}/{fdc_id}"

    response = requests.get(
        url,
        params={
            "api_key": API_KEY
        },
        timeout=30
    )

    if response.status_code != 200:
        raise RuntimeError(
            f"USDA API returned HTTP "
            f"{response.status_code}"
        )

    return response.json()


def extract_nutrition(food):

    result = {
        "calories": None,
        "protein": None,
        "carbs": None,
        "fat": None
    }

    nutrients = food.get(
        "foodNutrients",
        []
    )

    for item in nutrients:

        nutrient = item.get(
            "nutrient",
            {}
        )

        name = nutrient.get(
            "name",
            ""
        ).lower()

        unit = nutrient.get(
            "unitName",
            ""
        ).lower()

        amount = item.get("amount")

        if amount is None:
            continue

        # Calories
        if (
            name == "energy"
            and unit == "kcal"
        ):
            result["calories"] = amount

        # Protein
        elif name == "protein":
            result["protein"] = amount

        # Carbohydrate
        elif (
            "carbohydrate" in name
            and "difference" in name
        ):
            result["carbs"] = amount

        # Fat
        elif name == "total lipid (fat)":
            result["fat"] = amount

    return result


def main():

    print("=" * 80)
    print(
        "FOODCALORIEAI - BUILD NUTRITION DATABASE"
    )
    print("=" * 80)

    rows = []

    for food_name, fdc_id in FOOD_DATABASE.items():

        print()
        print(f"Processing: {food_name}")
        print(f"FDC ID    : {fdc_id}")

        try:

            food = get_food_detail(
                fdc_id
            )

            nutrition = extract_nutrition(
                food
            )

            description = food.get(
                "description",
                ""
            )

            print(
                f"USDA Food : {description}"
            )

            print(
                f"Calories  : "
                f"{nutrition['calories']}"
            )

            print(
                f"Protein   : "
                f"{nutrition['protein']}"
            )

            print(
                f"Carbs     : "
                f"{nutrition['carbs']}"
            )

            print(
                f"Fat       : "
                f"{nutrition['fat']}"
            )

            # Kiểm tra thiếu nutrient
            missing = [
                key
                for key, value
                in nutrition.items()
                if value is None
            ]

            if missing:

                print(
                    "WARNING: Missing nutrients:",
                    ", ".join(missing)
                )

            rows.append({
                "food_name": food_name,

                "calories_per_100g":
                    nutrition["calories"],

                "protein_per_100g":
                    nutrition["protein"],

                "carbs_per_100g":
                    nutrition["carbs"],

                "fat_per_100g":
                    nutrition["fat"],

                "source":
                    "USDA FoodData Central",

                "source_food":
                    description,

                "fdc_id":
                    fdc_id
            })

        except Exception as error:

            print(
                f"ERROR: {error}"
            )

        time.sleep(0.3)

    # Tạo folder data nếu chưa tồn tại
    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        fieldnames = [
            "food_name",
            "calories_per_100g",
            "protein_per_100g",
            "carbs_per_100g",
            "fat_per_100g",
            "source",
            "source_food",
            "fdc_id"
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        writer.writerows(rows)

    print()
    print("=" * 80)
    print("DATABASE CREATED")
    print("=" * 80)

    print(
        f"Saved to: {OUTPUT_FILE}"
    )

    print(
        f"Foods: {len(rows)}"
    )


if __name__ == "__main__":
    main()
