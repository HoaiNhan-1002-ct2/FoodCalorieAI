
from scripts.fetch_nutrition import (
    get_food_detail,
    extract_nutrition
)

fdc_id = 172403

chicken_grams = 200
lime_leaves_grams = 3

total_grams = chicken_grams + lime_leaves_grams

food = get_food_detail(fdc_id)
nutrition = extract_nutrition(food)

print("=== THONG TIN USDA ===")
print("Ten:", food.get("description"))
print("FDC ID:", fdc_id)
print("Dinh duong / 100g:", nutrition)

print("\n=== CONG THUC ===")
print(f"Thit ga chin: {chicken_grams}g")
print(f"La chanh: {lime_leaves_grams}g (chua tinh dinh duong)")
print(f"Tong khoi luong gia dinh: {total_grams}g")

total = {}

for key in ["calories", "protein", "carbs", "fat"]:
    value = nutrition.get(key)

    if value is None:
        raise ValueError(f"Thieu du lieu: {key}")

    total[key] = float(value) * chicken_grams / 100

print("\n=== DINH DUONG TOAN BO CONG THUC ===")

for key, value in total.items():
    print(f"{key}: {round(value, 2)}")

print("\n=== DINH DUONG TREN 100G ===")

for key, value in total.items():
    per_100g = value / total_grams * 100
    print(f"{key}: {round(per_100g, 2)}")
