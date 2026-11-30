from datetime import date, datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy.dialects.mysql import insert

from backend.core.database import get_db
from backend.models.user import User
from backend.models.nutrition_goal import NutritionGoal
from backend.routers.auth import get_current_user
from backend.schemas.nutrition_goal import NutritionGoalRequest

from backend.services.nutrition_goal_service import (
    get_goal,
    serialize_goal,
    calculate_goal_progress
)


router = APIRouter(
    prefix="/api/goals",
    tags=["Nutrition Goals"]
)


def today_vietnam():
    return datetime.now(
        timezone(timedelta(hours=7))
    ).date()


@router.get("")
def read_goal(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return {
        "status": "success",
        "goal": serialize_goal(
            get_goal(db, current_user.id)
        )
    }


@router.put("")
def update_goal(
    request: NutritionGoalRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    values = request.model_dump()

    statement = insert(NutritionGoal).values(
        user_id=current_user.id,
        **values
    )

    statement = statement.on_duplicate_key_update(
        **values
    )

    try:
        db.execute(statement)
        db.commit()
    except Exception:
        db.rollback()
        raise

    return {
        "status": "success",
        "message": "Nutrition goal saved successfully.",
        "goal": serialize_goal(
            get_goal(db, current_user.id)
        )
    }


@router.get("/progress")
def read_goal_progress(
    meal_date: date | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    selected_date = meal_date or today_vietnam()

    return {
        "status": "success",
        **calculate_goal_progress(
            db,
            current_user.id,
            selected_date
        )
    }
