
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from backend.core.database import get_db
from backend.models.user import User
from backend.models.analysis import AnalysisHistory
from backend.schemas.nutrition import UpdateAnalysisPortionsRequest
from backend.services.nutrition_service import calculate_nutrition
from backend.routers.auth import get_current_user


router = APIRouter(
    prefix="/api/history",
    tags=["Analysis History"],
)


def serialize_food(food):
    return {
        "id": food.id,
        "food_name": food.food_name,
        "confidence": (
            float(food.confidence)
            if food.confidence is not None else None
        ),
        "estimated_grams": (
            float(food.estimated_grams)
            if food.estimated_grams is not None else None
        ),
        "calories": (
            float(food.calories)
            if food.calories is not None else None
        ),
        "protein": (
            float(food.protein)
            if food.protein is not None else None
        ),
        "carbs": (
            float(food.carbs)
            if food.carbs is not None else None
        ),
        "fat": (
            float(food.fat)
            if food.fat is not None else None
        ),
    }


def serialize_analysis(analysis, include_foods=False):
    result = {
        "id": analysis.id,
        "user_sequence": analysis.user_sequence,
        "total_detected": analysis.total_detected,
        "total_estimated_grams": (
            float(analysis.total_estimated_grams)
            if analysis.total_estimated_grams is not None else None
        ),
        "weight_source": analysis.weight_source,
        "nutrition_status": analysis.nutrition_status,
        "total_calories": (
            float(analysis.total_calories)
            if analysis.total_calories is not None else None
        ),
        "total_protein": (
            float(analysis.total_protein)
            if analysis.total_protein is not None else None
        ),
        "total_carbs": (
            float(analysis.total_carbs)
            if analysis.total_carbs is not None else None
        ),
        "total_fat": (
            float(analysis.total_fat)
            if analysis.total_fat is not None else None
        ),
        "created_at": analysis.created_at,
    }

    if include_foods:
        result["foods"] = [
            serialize_food(food)
            for food in analysis.foods
        ]

    return result


# ==========================================
# LẤY DANH SÁCH LỊCH SỬ CỦA USER
# ==========================================

@router.get("")
def get_history(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    statement = (
        select(AnalysisHistory)
        .where(AnalysisHistory.user_id == current_user.id)
        .order_by(
            AnalysisHistory.created_at.desc(),
            AnalysisHistory.id.desc(),
        )
        .offset(offset)
        .limit(limit)
    )

    analyses = db.scalars(statement).all()

    return {
        "items": [
            serialize_analysis(analysis)
            for analysis in analyses
        ],
        "limit": limit,
        "offset": offset,
    }


# ==========================================
# XEM CHI TIẾT MỘT LẦN PHÂN TÍCH
# ==========================================

@router.get("/{analysis_id}")
def get_history_detail(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    statement = (
        select(AnalysisHistory)
        .options(selectinload(AnalysisHistory.foods))
        .where(
            AnalysisHistory.id == analysis_id,
            AnalysisHistory.user_id == current_user.id,
        )
    )

    analysis = db.scalar(statement)

    if analysis is None:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy lịch sử phân tích.",
        )

    return serialize_analysis(
        analysis,
        include_foods=True,
    )


# ==========================================
# XÓA MỘT LẦN PHÂN TÍCH
# ==========================================

@router.delete("/{analysis_id}")
def delete_history(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    statement = select(AnalysisHistory).where(
        AnalysisHistory.id == analysis_id,
        AnalysisHistory.user_id == current_user.id,
    )

    analysis = db.scalar(statement)

    if analysis is None:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy lịch sử phân tích.",
        )

    db.delete(analysis)
    db.commit()

    return {
        "message": "Đã xóa lịch sử phân tích thành công.",
        "analysis_id": analysis_id,
    }


@router.patch("/{analysis_id}/portions")
def update_history_portions(
    analysis_id: int,
    request: UpdateAnalysisPortionsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # 1. Chỉ lấy lịch sử thuộc tài khoản hiện tại
    statement = (
        select(AnalysisHistory)
        .options(selectinload(AnalysisHistory.foods))
        .where(
            AnalysisHistory.id == analysis_id,
            AnalysisHistory.user_id == current_user.id,
        )
        .with_for_update()
    )

    analysis = db.scalar(statement)

    if analysis is None:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy lịch sử phân tích.",
        )

    # 2. Kiểm tra danh sách món được gửi lên
    stored_foods = {
        food.id: food
        for food in analysis.foods
    }

    requested_ids = [
        item.food_id
        for item in request.foods
    ]

    if (
        len(requested_ids) != len(set(requested_ids))
        or set(requested_ids) != set(stored_foods)
    ):
        raise HTTPException(
            status_code=422,
            detail=(
                "Danh sách món ăn không khớp với "
                "lịch sử phân tích."
            ),
        )

    # 3. Tính toán trước khi cập nhật database
    calculations = []

    for item in request.foods:
        food = stored_foods[item.food_id]

        nutrition = calculate_nutrition(
            food_name=food.food_name,
            grams=item.grams,
        )

        if nutrition is None:
            raise HTTPException(
                status_code=422,
                detail=(
                    "Chưa có dữ liệu dinh dưỡng cho món: "
                    + food.food_name
                ),
            )

        calculations.append(
            (food, item.grams, nutrition)
        )

    # 4. Cập nhật tất cả món trong một transaction
    try:
        total_grams = 0.0
        total_calories = 0.0
        total_protein = 0.0
        total_carbs = 0.0
        total_fat = 0.0

        for food, grams, nutrition in calculations:
            food.estimated_grams = round(grams, 2)
            food.calories = nutrition["calories"]
            food.protein = nutrition["protein"]
            food.carbs = nutrition["carbs"]
            food.fat = nutrition["fat"]

            total_grams += grams
            total_calories += nutrition["calories"]
            total_protein += nutrition["protein"]
            total_carbs += nutrition["carbs"]
            total_fat += nutrition["fat"]

        analysis.total_detected = len(analysis.foods)
        analysis.total_estimated_grams = round(total_grams, 2)
        analysis.total_calories = round(total_calories, 2)
        analysis.total_protein = round(total_protein, 2)
        analysis.total_carbs = round(total_carbs, 2)
        analysis.total_fat = round(total_fat, 2)

        analysis.weight_source = "manual"
        analysis.nutrition_status = "calculated"

        db.commit()
        db.refresh(analysis)

    except Exception:
        db.rollback()
        raise

    return serialize_analysis(
        analysis,
        include_foods=True,
    )
