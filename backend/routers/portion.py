
from fastapi import APIRouter, HTTPException

from backend.schemas.nutrition import MultipleNutritionRequest
from backend.services.nutrition_service import calculate_nutrition

router = APIRouter()


@router.post("/api/nutrition/calculate-multiple")
def calculate_multiple_nutrition(
    request: MultipleNutritionRequest
):
    foods = []

    total_grams = 0.0
    total_calories = 0.0
    total_protein = 0.0
    total_carbs = 0.0
    total_fat = 0.0

    missing_foods = []

    for item in request.foods:
        nutrition = calculate_nutrition(
            food_name=item.food_name,
            grams=item.grams
        )

        if nutrition is None:
            missing_foods.append(item.food_name)
            continue

        foods.append({
            "name": item.food_name,
            "estimated_grams": item.grams,
            "nutrition": nutrition
        })

        total_grams += item.grams
        total_calories += nutrition["calories"]
        total_protein += nutrition["protein"]
        total_carbs += nutrition["carbs"]
        total_fat += nutrition["fat"]

    if missing_foods:
        raise HTTPException(
            status_code=422,
            detail=(
                "Chưa có dữ liệu dinh dưỡng cho: "
                + ", ".join(missing_foods)
            )
        )

    return {
        "nutrition_status": "calculated",
        "total_detected": len(foods),
        "total_estimated_grams": round(total_grams, 2),
        "weight_source": "manual",
        "foods": foods,
        "total_calories": round(total_calories, 2),
        "total_protein": round(total_protein, 2),
        "total_carbs": round(total_carbs, 2),
        "total_fat": round(total_fat, 2)
    }
