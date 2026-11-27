
from scripts.fetch_nutrition import (
    search_food,
    get_food_detail,
    extract_nutrition
)

ingredients = {
    "Rice flour": 1850618,
    "Shrimp cooked": 175180,
    "Canola oil": 172336
}

print("=== KIEM TRA NGUYEN LIEU DA CO ===")

for name, fdc_id in ingredients.items():
    try:
        food = get_food_detail(fdc_id)
        nutrition = extract_nutrition(food)

        print(f"\nNguyen lieu: {name}")
        print(f"FDC ID: {fdc_id}")
        print(f"Ten USDA: {food.get('description')}")
        print(f"Dinh duong / 100g: {nutrition}")

    except Exception as error:
        print("Loi:", error)

print("\n=== TIM NGUYEN LIEU CON THIEU ===")

keywords = [
    "Pork, cooked",
    "Pork, fresh, loin, cooked",
    "Mung bean sprouts, raw",
    "Bean sprouts, raw"
]

seen_ids = set()

for keyword in keywords:
    print(f"\n--- {keyword} ---")

    try:
        results = search_food(keyword)

        if isinstance(results, dict):
            results = results.get("foods", [])

        for food in results[:8]:
            fdc_id = food.get("fdcId")

            if not fdc_id or fdc_id in seen_ids:
                continue

            seen_ids.add(fdc_id)

            print(
                f"FDC ID: {fdc_id} | "
                f"{food.get('description')} | "
                f"{food.get('dataType')}"
            )

    except Exception as error:
        print("Loi:", error)
