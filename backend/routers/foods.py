
# backend/routers/foods.py

from fastapi import APIRouter, Depends, Query

from backend.models.user import User
from backend.routers.auth import get_current_user
from backend.services.food_names_vi import search_food_names
from backend.services.nutrition_service import load_nutrition_data


router = APIRouter(
    prefix="/api/foods",
    tags=["Foods"]
)


@router.get("/search")
def search_foods(
    q: str = Query(default="", max_length=150),
    current_user: User = Depends(get_current_user),
):
    """
    Tìm món ăn bằng tên tiếng Việt hoặc tiếng Anh.

    Chỉ trả về món có dữ liệu trong nutrition.csv.
    Yêu cầu đăng nhập.
    """

    nutrition_data = load_nutrition_data()

    available_foods = list(nutrition_data.keys())

    results = search_food_names(
        query=q,
        available_foods=available_foods,
    )

    return {
        "status": "success",
        "query": q,
        "total": len(results),
        "foods": results,
    }
