
import csv
from pathlib import Path

from scripts.fetch_nutrition import (
    search_food,
    get_food_detail,
    extract_nutrition
)

ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = ROOT / "data" / "ingredient_recipes.csv"
OUTPUT_FILE = ROOT / "data" / "ingredient_candidates.csv"


def main():
    with open(INPUT_FILE, "r", encoding="utf-8-sig", newline="") as f:
        recipes = list(csv.DictReader(f))

    ingredients = sorted(set(
        row["ingredient"].strip()
        for row in recipes
    ))

    print(f"So nguyen lieu can tim: {len(ingredients)}")

    results = []

    for ingredient in ingredients:
        print(f"\nDang tim: {ingredient}")

        try:
            foods = search_food(ingredient)

            if isinstance(foods, dict):
                foods = foods.get("foods", [])

            for food in foods[:5]:
                fdc_id = food.get("fdcId")

                if not fdc_id:
                    continue

                detail = get_food_detail(fdc_id)
                nutrition = extract_nutrition(detail)

                results.append({
                    "ingredient": ingredient,
                    "fdc_id": fdc_id,
                    "source_food": detail.get("description", ""),
                    "data_type": detail.get("dataType", ""),
                    "calories_per_100g": nutrition.get("calories"),
                    "protein_per_100g": nutrition.get("protein"),
                    "carbs_per_100g": nutrition.get("carbs"),
                    "fat_per_100g": nutrition.get("fat"),
                    "selected": "no"
                })

                print(
                    f"  {fdc_id} | "
                    f"{detail.get('description')} | "
                    f"{nutrition.get('calories')} kcal"
                )

        except Exception as error:
            print(f"Loi khi tim {ingredient}: {error}")

    fields = [
        "ingredient",
        "fdc_id",
        "source_food",
        "data_type",
        "calories_per_100g",
        "protein_per_100g",
        "carbs_per_100g",
        "fat_per_100g",
        "selected"
    ]

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(results)

    print("\n=== KET QUA ===")
    print(f"So nguyen lieu: {len(ingredients)}")
    print(f"So ung vien USDA: {len(results)}")
    print(f"Da luu: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
