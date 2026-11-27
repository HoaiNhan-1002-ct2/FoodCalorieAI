
from scripts.fetch_nutrition import (
    get_food_detail,
    extract_nutrition
)

foods = [
    {
        "name": "Pork belly",
        "fdc_id": 2705901
    },
    {
        "name": "Fully cooked pork belly",
        "fdc_id": 2522476
    },
    {
        "name": "Taro, cooked",
        "fdc_id": 2709567
    }
]

for item in foods:
    print("\n" + "=" * 55)

    try:
        food = get_food_detail(item["fdc_id"])
        nutrition = extract_nutrition(food)

        print("Nguyen lieu:", item["name"])
        print("FDC ID:", item["fdc_id"])
        print("Ten USDA:", food.get("description"))
        print("Loai du lieu:", food.get("dataType"))
        print("Thuong hieu:", food.get("brandOwner"))
        print("Thanh phan:", food.get("ingredients"))
        print("Dinh duong / 100g:", nutrition)

    except Exception as error:
        print("Loi:", error)
