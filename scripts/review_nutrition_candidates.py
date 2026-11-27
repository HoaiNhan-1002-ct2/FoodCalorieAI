
import csv
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = ROOT / "data" / "nutrition_candidates.csv"
OUTPUT_FILE = ROOT / "data" / "nutrition_review.csv"


def is_valid_number(value):
    if value is None or str(value).strip() == "":
        return False

    try:
        return float(value) >= 0
    except ValueError:
        return False


def main():
    if not INPUT_FILE.exists():
        print(f"Khong tim thay: {INPUT_FILE}")
        return

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:
        reader = csv.DictReader(
            line for line in file if line.strip()
        )
        candidates = list(reader)

    required_fields = [
        "calories_per_100g",
        "protein_per_100g",
        "carbs_per_100g",
        "fat_per_100g"
    ]

    valid_candidates = []

    for item in candidates:
        if all(
            is_valid_number(item.get(field))
            for field in required_fields
        ):
            valid_candidates.append(item)

    grouped = defaultdict(list)

    for item in valid_candidates:
        grouped[item["food_name"]].append(item)

    fieldnames = [
        "food_name",
        "fdc_id",
        "source_food",
        "data_type",
        "calories_per_100g",
        "protein_per_100g",
        "carbs_per_100g",
        "fat_per_100g",
        "review_status",
        "review_note"
    ]

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        for food_name, items in grouped.items():
            print(f"\nMON AN: {food_name}")

            for item in items:
                print(
                    f"  FDC {item['fdc_id']} | "
                    f"{item['source_food']} | "
                    f"{item['calories_per_100g']} kcal"
                )

                writer.writerow({
                    "food_name": food_name,
                    "fdc_id": item["fdc_id"],
                    "source_food": item["source_food"],
                    "data_type": item["data_type"],
                    "calories_per_100g": item["calories_per_100g"],
                    "protein_per_100g": item["protein_per_100g"],
                    "carbs_per_100g": item["carbs_per_100g"],
                    "fat_per_100g": item["fat_per_100g"],
                    "review_status": "pending",
                    "review_note": ""
                })

    print("\n=== KET QUA ===")
    print(f"Tong ung vien ban dau: {len(candidates)}")
    print(f"Ung vien du 4 chi so: {len(valid_candidates)}")
    print(f"So mon co ung vien: {len(grouped)}")
    print(f"File danh gia: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
