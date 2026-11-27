from sqlalchemy.orm import Session

from backend.models.analysis import (
    AnalysisHistory,
    AnalysisFood,
)

from sqlalchemy import text
from sqlalchemy.exc import IntegrityError


# ============================================
# LƯU LỊCH SỬ PHÂN TÍCH VÀO MYSQL
# ============================================

def save_analysis(
    db: Session,
    user_id: int,
    result: dict,
    image_path: str | None = None,
) -> AnalysisHistory:
    """
    Lưu kết quả phân tích món ăn của người dùng.

    result: dữ liệu trả về từ API predict-nutrition.
    """

    # 1. Tạo bản ghi lịch sử
    analysis = AnalysisHistory(
        user_id=user_id,
        image_path=image_path,
        total_detected=result["total_detected"],
        total_estimated_grams=result.get(
            "total_estimated_grams"
        ),
        weight_source=result.get("weight_source"),
        nutrition_status=result.get("nutrition_status"),
        total_calories=result.get("total_calories"),
        total_protein=result.get("total_protein"),
        total_carbs=result.get("total_carbs"),
        total_fat=result.get("total_fat"),
    )

    # 2. Thêm danh sách món ăn
    for food in result.get("foods", []):
        nutrition = food.get("nutrition") or {}

        analysis_food = AnalysisFood(
            food_name=food["name"],
            confidence=food.get("confidence"),
            estimated_grams=food.get("estimated_grams"),
            calories=nutrition.get("calories"),
            protein=nutrition.get("protein"),
            carbs=nutrition.get("carbs"),
            fat=nutrition.get("fat"),
        )

        analysis.foods.append(analysis_food)

    # 3. Lưu tất cả trong cùng một transaction
    try:
        db.execute(
            text("""
                INSERT INTO analysis_sequence_counters
                    (user_id, last_sequence)
                VALUES (:user_id, 1)
                ON DUPLICATE KEY UPDATE
                    last_sequence = last_sequence + 1
            """),
            {"user_id": user_id},
        )

        next_sequence = db.execute(
            text("""
                SELECT last_sequence
                FROM analysis_sequence_counters
                WHERE user_id = :user_id
            """),
            {"user_id": user_id},
        ).scalar_one()

        analysis.user_sequence = next_sequence

        db.add(analysis)
        db.commit()
        db.refresh(analysis)

    except Exception:
        db.rollback()
        raise

    return analysis
