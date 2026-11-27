
from scripts.fetch_nutrition import (
    get_food_detail,
    extract_nutrition
)

ingredients = [
    {"name": "Rice flour", "fdc_id": 1850618, "grams": 100},
    {"name": "Shrimp, cooked", "fdc_id": 175180, "grams": 50},
    {"name": "Pork loin, cooked", "fdc_id": 168254, "grams": 50},
    {"name": "Mung bean sprouts", "fdc_id": 169957, "grams": 50},
    {"name": "Canola oil", "fdc_id": 172336, "grams": 15}
]

water_added = 150
water_evaporated = 65

ingredient_weight = sum(item["grams"] for item in ingredients)
final_weight = ingredient_weight + water_added - water_evaporated

total = {
    "calories": 0.0,
    "protein": 0.0,
    "carbs": 0.0,
    "fat": 0.0
}

for ingredient in ingredients:
    food = get_food_detail(ingredient["fdc_id"])
    nutrition = extract_nutrition(food)

    print(f"\nNguyen lieu: {ingredient['name']}")
    print(f"Khoi luong: {ingredient['grams']}g")
    print(f"USDA: {food.get('description')}")
    print(f"Dinh duong / 100g: {nutrition}")

    ratio = ingredient["grams"] / 100

    for key in total:
        value = nutrition.get(key)

        if value is None:
            raise ValueError(
                f"Thieu {key} cho FDC {ingredient['fdc_id']}"
            )

        total[key] += float(value) * ratio

print("\n=== KHOI LUONG ===")
print(f"Tong nguyen lieu: {ingredient_weight}g")
print(f"Nuoc them vao: {water_added}g")
print(f"Nuoc bay hoi gia dinh: {water_evaporated}g")
print(f"Khoi luong thanh pham gia dinh: {final_weight}g")

print("\n=== DINH DUONG TOAN BO CONG THUC ===")
for key, value in total.items():
    print(f"{key}: {round(value, 2)}")

print("\n=== DINH DUONG TREN 100G ===")
for key, value in total.items():
    print(f"{key}: {round(value / final_weight * 100, 2)}")
