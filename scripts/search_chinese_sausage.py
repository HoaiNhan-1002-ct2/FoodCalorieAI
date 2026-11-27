
from scripts.fetch_nutrition import (
    search_food,
    get_food_detail,
    extract_nutrition
)

keywords = [
    "lap cheong",
    "lap xuong",
    "Chinese sweet sausage",
    "Chinese dried sausage",
    "Chinese pork sausage",
    "Chinese style sausage"
]

seen_ids = set()

for keyword in keywords:
    print(f"\n=== TIM KIEM: {keyword} ===")

    try:
        foods = search_food(keyword)

        if isinstance(foods, dict):
            foods = foods.get("foods", [])

        for food in foods[:10]:
            fdc_id = food.get("fdcId")

            if not fdc_id or fdc_id in seen_ids:
                continue

            seen_ids.add(fdc_id)

            detail = get_food_detail(fdc_id)
            nutrition = extract_nutrition(detail)

            print(
                f"FDC: {fdc_id} | "
                f"{detail.get('description')} | "
                f"{nutrition.get('calories')} kcal"
            )

    except Exception as error:
        print(f"Loi: {error}")

print(f"\nTong so ung vien khac nhau: {len(seen_ids)}")
