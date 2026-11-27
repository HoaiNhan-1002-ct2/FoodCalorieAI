
import csv
from pathlib import Path

from scripts.fetch_nutrition import (
    search_food,
    get_food_detail,
    extract_nutrition
)

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_FILE = ROOT / "data" / "ingredient_refined_candidates.csv"

SEARCH_TERMS = {
    "chicken cooked": [
        "chicken breast meat cooked roasted",
        "chicken meat stewed"
    ],
    "chinese pork sausage": [
        "Chinese sausage lap cheong",
        "Chinese style pork sausage"
    ],
    "steamed wheat bun": [
        "steamed bun bao",
        "steamed bread bun"
    ],
    "lime leaves": [
        "kaffir lime leaves",
        "makrut lime leaves"
    ],
    "squid cooked": [
        "squid steamed",
        "squid boiled"
    ]
}


def main():
    rows = []

    for ingredient, keywords in SEARCH_TERMS.items():
        print(f"\n=== {ingredient.upper()} ===")

        seen_ids = set()

        for keyword in keywords:
            print(f"\nTim kiem: {keyword}")

            try:
                foods = search_food(keyword)

                if isinstance(foods, dict):
                    foods = foods.get("foods", [])

                for food in foods[:5]:
                    fdc_id = food.get("fdcId")

                    if not fdc_id or fdc_id in seen_ids:
                        continue

                    seen_ids.add(fdc_id)

                    detail = get_food_detail(fdc_id)
                    nutrition = extract_nutrition(detail)

                    print(
                        f"  {fdc_id} | "
                        f"{detail.get('description')} | "
                        f"{nutrition.get('calories')} kcal"
                    )

                    rows.append({
                        "ingredient": ingredient,
                        "search_keyword": keyword,
                        "fdc_id": fdc_id,
                        "source_food": detail.get("description", ""),
                        "data_type": detail.get("dataType", ""),
                        "calories_per_100g": nutrition.get("calories"),
                        "protein_per_100g": nutrition.get("protein"),
                        "carbs_per_100g": nutrition.get("carbs"),
                        "fat_per_100g": nutrition.get("fat")
                    })

            except Exception as error:
                print(f"Loi: {error}")

    fields = [
        "ingredient",
        "search_keyword",
        "fdc_id",
        "source_food",
        "data_type",
        "calories_per_100g",
        "protein_per_100g",
        "carbs_per_100g",
        "fat_per_100g"
    ]

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    print("\n=== KET QUA ===")
    print(f"So nguyen lieu tim lai: {len(SEARCH_TERMS)}")
    print(f"So ung vien: {len(rows)}")
    print(f"Da luu: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
