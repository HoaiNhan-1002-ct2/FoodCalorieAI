from nutrition_service import NutritionService


def main():

    service = NutritionService()

    print("=" * 60)
    print("FOOD CALORIE AI - NUTRITION TEST")
    print("=" * 60)

    foods = [
        ("rice", 180),
        ("fried chicken", 150),
        ("green salad", 100),
    ]

    total_calories = 0

    for food_name, weight_g in foods:

        result = service.calculate(
            food_name,
            weight_g
        )

        total_calories += result["calories"]

        print()
        print(f"Food     : {result['food_name']}")
        print(f"Weight   : {result['weight_g']} g")
        print(f"Calories : {result['calories']} kcal")
        print(f"Protein  : {result['protein_g']} g")
        print(f"Carbs    : {result['carbs_g']} g")
        print(f"Fat      : {result['fat_g']} g")

    print()
    print("=" * 60)
    print(
        f"TOTAL CALORIES: "
        f"{round(total_calories, 2)} kcal"
    )
    print("=" * 60)


if __name__ == "__main__":
    main()