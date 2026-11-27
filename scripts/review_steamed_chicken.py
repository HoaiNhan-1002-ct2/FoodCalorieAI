
from scripts.fetch_nutrition import (
    get_food_detail,
    extract_nutrition
)

fdc_ids = [
    172403,
    171477,
    171075
]

for fdc_id in fdc_ids:
    print("\n" + "=" * 55)

    try:
        food = get_food_detail(fdc_id)
        nutrition = extract_nutrition(food)

        print("FDC ID:", fdc_id)
        print("Ten USDA:", food.get("description"))
        print("Loai du lieu:", food.get("dataType"))
        print("Dinh duong / 100g:", nutrition)

    except Exception as error:
        print("Loi:", error)
