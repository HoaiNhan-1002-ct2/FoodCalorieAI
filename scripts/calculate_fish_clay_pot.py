
from scripts.fetch_nutrition import (
    get_food_detail,
    extract_nutrition
)

ingredients = [
    {
        "name": "Fish, cooked, as ingredient",
        "fdc_id": 2710783,
        "grams": 200
    },
    {
        "name": "Fish sauce",
        "fdc_id": 2706457,
        "grams": 15
    },
    {
        "name": "Sugar, brown",
        "fdc_id": 2710260,
        "grams": 10
    }
]

total_grams = 0

total = {
    "calories": 0,
    "protein": 0,
    "carbs": 0,
    "fat": 0
}

for ingredient in ingredients:
    food = get_food_detail(ingredient["fdc_id"])
    nutrition = extract_nutrition(food)

    grams = ingredient["grams"]
    ratio = grams / 100

    print(f"\nNguyen lieu: {ingredient['name']}")
    print(f"Khoi luong: {grams}g")
    print(f"USDA: {food.get('description')}")
    print(f"Dinh duong / 100g: {nutrition}")

    for key in total:
        value = nutrition.get(key)

        if value is None:
            raise ValueError(
                f"Thieu {key} cho FDC {ingredient['fdc_id']}"
            )

        total[key] += float(value) * ratio

    total_grams += grams

print("\n=== DINH DUONG TOAN BO CONG THUC ===")
print(f"Tong khoi luong gia dinh: {total_grams}g")

for key, value in total.items():
    print(f"{key}: {round(value, 2)}")

print("\n=== DINH DUONG TREN 100G ===")

for key, value in total.items():
    per_100g = value / total_grams * 100
    print(f"{key}: {round(per_100g, 2)}")
