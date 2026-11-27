
import csv
from functools import lru_cache
from backend.core.config import NUTRITION_CSV_PATH

NUTRITION_PATH = NUTRITION_CSV_PATH

@lru_cache(maxsize=1)
def load_nutrition_data():
    """
    Đọc dữ liệu dinh dưỡng từ file CSV.
    Mỗi món ăn được tra cứu bằng food_name.
    """

    if not NUTRITION_PATH.exists():
        raise FileNotFoundError(
            f"Không tìm thấy file: {NUTRITION_PATH}"
        )

    nutrition_data = {}

    with open(
        NUTRITION_PATH,
        mode="r",
        encoding="utf-8-sig",
        newline=""
    ) as file:
        reader = csv.DictReader(file)

        for row in reader:
            food_name = row["food_name"].strip().lower()

            nutrition_data[food_name] = {
                "calories_per_100g": float(row["calories_per_100g"]),
                "protein_per_100g": float(row["protein_per_100g"]),
                "carbs_per_100g": float(row["carbs_per_100g"]),
                "fat_per_100g": float(row["fat_per_100g"]),
                "source": row["source"],
                "source_food": row["source_food"],
                "fdc_id": row["fdc_id"]
            }

    return nutrition_data


def get_food_nutrition(food_name: str):
    """
    Tra cứu thông tin dinh dưỡng của món ăn.
    """

    nutrition_data = load_nutrition_data()

    return nutrition_data.get(
        food_name.strip().lower()
    )


def calculate_nutrition(food_name: str, grams: float):
    """
    Tính dinh dưỡng dựa trên khối lượng khẩu phần.
    """

    if grams <= 0:
        raise ValueError("Khối lượng phải lớn hơn 0 gram.")

    food = get_food_nutrition(food_name)

    if food is None:
        return None

    ratio = grams / 100

    return {
        "food_name": food_name,
        "grams": grams,
        "calories": round(food["calories_per_100g"] * ratio, 2),
        "protein": round(food["protein_per_100g"] * ratio, 2),
        "carbs": round(food["carbs_per_100g"] * ratio, 2),
        "fat": round(food["fat_per_100g"] * ratio, 2),
        "source": food["source"],
        "source_food": food["source_food"],
        "fdc_id": food["fdc_id"]
    }
