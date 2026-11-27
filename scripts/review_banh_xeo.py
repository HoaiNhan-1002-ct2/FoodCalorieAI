
from scripts.fetch_nutrition import (
    get_food_detail,
    extract_nutrition
)

ingredients = [
    {
        "name": "Pork loin, cooked",
        "fdc_id": 168254
    },
    {
        "name": "Pork loin, lean and fat, cooked",
        "fdc_id": 167842
    },
    {
        "name": "Mung bean sprouts, raw",
        "fdc_id": 169957
    },
    {
        "name": "Bean sprouts, raw",
        "fdc_id": 2709768
    }
]

for ingredient in ingredients:
    print("\n" + "=" * 55)

    try:
        food = get_food_detail(ingredient["fdc_id"])
        nutrition = extract_nutrition(food)

        print("Nguyen lieu:", ingredient["name"])
        print("FDC ID:", ingredient["fdc_id"])
        print("Ten USDA:", food.get("description"))
        print("Loai du lieu:", food.get("dataType"))
        print("Dinh duong / 100g:", nutrition)

    except Exception as error:
        print("Loi:", error)
