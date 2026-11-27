
import csv
from pathlib import Path

from scripts.fetch_nutrition import (
    search_food,
    get_food_detail,
    extract_nutrition
)


ROOT = Path(__file__).resolve().parents[1]

MISSING_CSV = ROOT / "data" / "nutrition_missing.csv"

OUTPUT_CSV = ROOT / "data" / "nutrition_candidates.csv"


def main():
    if not MISSING_CSV.exists():
        print(f"Khong tim thay file: {MISSING_CSV}")
        return

    candidates = []

    with open(
        MISSING_CSV,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:
        foods = list(csv.DictReader(file))

    for food in foods:
        food_name = food["food_name"]
        keyword = food["search_keyword"]

        print(f"\nDang tim: {food_name}")
        print(f"Tu khoa: {keyword}")

        try:
            search_result = search_food(keyword)
            results = search_result.get("foods", [])

            if not results:
                print("Khong tim thay ket qua.")
                continue

            for item in results:
                fdc_id = item.get("fdcId")
                description = item.get("description", "")
                data_type = item.get("dataType", "")

                if not fdc_id:
                    continue

                detail = get_food_detail(fdc_id)
                nutrition = extract_nutrition(detail)

                candidate = {
                    "food_name": food_name,
                    "search_keyword": keyword,
                    "fdc_id": fdc_id,
                    "source_food": description,
                    "data_type": data_type,
                    "calories_per_100g": nutrition["calories"],
                    "protein_per_100g": nutrition["protein"],
                    "carbs_per_100g": nutrition["carbs"],
                    "fat_per_100g": nutrition["fat"]
                }

                candidates.append(candidate)

                print(
                    f"  {fdc_id} | {description} | "
                    f"{nutrition['calories']} kcal"
                )

        except Exception as error:
            print(f"Loi khi tim {food_name}: {error}")

    if not candidates:
        print("\nKhong co du lieu de luu.")
        return

    with open(
        OUTPUT_CSV,
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(candidates[0].keys())
        )

        writer.writeheader()
        writer.writerows(candidates)

    print("\nHOAN THANH!")
    print(f"Da luu {len(candidates)} ket qua.")
    print(f"File: {OUTPUT_CSV}")


if __name__ == "__main__":
    main()
