
from fastapi import APIRouter, HTTPException

from backend.schemas.nutrition import NutritionRequest
from backend.services.nutrition_service import calculate_nutrition


router = APIRouter()


@router.post("/api/nutrition/calculate")
def calculate_food_nutrition(request: NutritionRequest):
    result = calculate_nutrition(
        food_name=request.food_name,
        grams=request.grams
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail=(
                "Không tìm thấy dữ liệu dinh dưỡng cho món: "
                f"{request.food_name}"
            )
        )

    return {
        "status": "success",
        "nutrition": result
    }
