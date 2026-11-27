
from scripts.fetch_nutrition import (
    get_food_detail,
    extract_nutrition
)

fdc_ids = [
    1863087,
    2618479,
    2066352,
    2593440
]

for fdc_id in fdc_ids:
    print("\n" + "=" * 55)

    try:
        food = get_food_detail(fdc_id)
        nutrition = extract_nutrition(food)

        print("FDC ID:", fdc_id)
        print("Ten:", food.get("description"))
        print("Thuong hieu:", food.get("brandOwner"))
        print("Loai du lieu:", food.get("dataType"))
        print("Thanh phan:", food.get("ingredients"))
        print("Dinh duong / 100g:", nutrition)

    except Exception as error:
        print("Loi:", error)
