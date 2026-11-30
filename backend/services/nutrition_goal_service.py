from datetime import date

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from backend.models.nutrition_goal import NutritionGoal
from backend.models.nutrition_diary import (
    NutritionDiaryEntry,
    NutritionDiaryFood
)


DEFAULT_GOALS = {
    "daily_calories": 2000.0,
    "daily_protein": 100.0,
    "daily_carbs": 250.0,
    "daily_fat": 65.0
}


def get_goal(db: Session, user_id: int):
    return db.scalar(
        select(NutritionGoal).where(
            NutritionGoal.user_id == user_id
        )
    )


def serialize_goal(goal):
    if goal is None:
        return {
            **DEFAULT_GOALS,
            "is_configured": False,
            "updated_at": None
        }

    return {
        "daily_calories": float(goal.daily_calories),
        "daily_protein": float(goal.daily_protein),
        "daily_carbs": float(goal.daily_carbs),
        "daily_fat": float(goal.daily_fat),
        "is_configured": True,
        "updated_at": goal.updated_at
    }


def get_daily_consumption(
    db: Session,
    user_id: int,
    meal_date: date
):
    row = db.execute(
        select(
            func.coalesce(
                func.sum(NutritionDiaryFood.calories), 0
            ),
            func.coalesce(
                func.sum(NutritionDiaryFood.protein), 0
            ),
            func.coalesce(
                func.sum(NutritionDiaryFood.carbs), 0
            ),
            func.coalesce(
                func.sum(NutritionDiaryFood.fat), 0
            ),
            func.count(NutritionDiaryFood.id)
        )
        .select_from(NutritionDiaryEntry)
        .join(
            NutritionDiaryFood,
            NutritionDiaryFood.diary_entry_id
            == NutritionDiaryEntry.id
        )
        .where(
            NutritionDiaryEntry.user_id == user_id,
            NutritionDiaryEntry.meal_date == meal_date
        )
    ).one()

    return {
        "calories": round(float(row[0]), 2),
        "protein": round(float(row[1]), 2),
        "carbs": round(float(row[2]), 2),
        "fat": round(float(row[3]), 2),
        "total_foods": int(row[4])
    }


def calculate_goal_progress(
    db: Session,
    user_id: int,
    meal_date: date
):
    goal = serialize_goal(get_goal(db, user_id))

    consumed = get_daily_consumption(
        db, user_id, meal_date
    )

    progress = {}

    for key in ("calories", "protein", "carbs", "fat"):
        target = goal[f"daily_{key}"]
        actual = consumed[key]

        progress[key] = {
            "target": target,
            "consumed": actual,
            "remaining": round(max(0, target - actual), 2),
            "exceeded": round(max(0, actual - target), 2),
            "percentage": round(actual / target * 100, 2)
        }

    return {
        "meal_date": meal_date,
        "goal": goal,
        "consumed": consumed,
        "progress": progress,
        "has_diary_data": consumed["total_foods"] > 0
    }
