from datetime import date, datetime, timedelta, time

from fastapi import (
    APIRouter, Depends, Query, HTTPException
)
from sqlalchemy import select, func, or_
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.permissions import require_admin
from backend.models.user import User

from backend.models.analysis import (
    AnalysisHistory,
    AnalysisFood
)

from backend.models.nutrition_diary import (
    NutritionDiaryEntry,
    NutritionDiaryFood
)

from backend.models.nutrition_goal import NutritionGoal
from backend.routers.nutrition_goal import today_vietnam

from backend.services.nutrition_goal_service import (
    serialize_goal,
    calculate_goal_progress
)


router = APIRouter(
    prefix="/api/admin",
    tags=["Admin Statistics"],
    dependencies=[Depends(require_admin)]
)


def count_records(db, model, *conditions):
    statement = select(func.count(model.id))

    if conditions:
        statement = statement.where(*conditions)

    return int(db.scalar(statement) or 0)


@router.get("/dashboard")
def get_dashboard(
    days: int = Query(default=7, ge=1, le=90),
    db: Session = Depends(get_db)
):
    today = today_vietnam()
    start_date = today - timedelta(days=days - 1)

    start_time = datetime.combine(
        start_date, time.min
    )

    end_time = datetime.combine(
        today + timedelta(days=1), time.min
    )

    total_users = count_records(db, User)

    active_users = count_records(
        db, User, User.is_active.is_(True)
    )

    admin_users = count_records(
        db, User, User.role == "admin"
    )

    total_analyses = count_records(
        db, AnalysisHistory
    )

    total_detected_foods = count_records(
        db, AnalysisFood
    )

    total_diary_entries = count_records(
        db, NutritionDiaryEntry
    )

    total_diary_foods = count_records(
        db, NutritionDiaryFood
    )

    total_goals = count_records(
        db, NutritionGoal
    )

    period_analyses = count_records(
        db,
        AnalysisHistory,
        AnalysisHistory.created_at >= start_time,
        AnalysisHistory.created_at < end_time
    )

    period_diary_entries = count_records(
        db,
        NutritionDiaryEntry,
        NutritionDiaryEntry.meal_date >= start_date,
        NutritionDiaryEntry.meal_date <= today
    )

    analysis_day = func.date(
        AnalysisHistory.created_at
    )

    analysis_rows = db.execute(
        select(
            analysis_day,
            func.count(AnalysisHistory.id)
        )
        .where(
            AnalysisHistory.created_at >= start_time,
            AnalysisHistory.created_at < end_time
        )
        .group_by(analysis_day)
    ).all()

    diary_rows = db.execute(
        select(
            NutritionDiaryEntry.meal_date,
            func.count(NutritionDiaryEntry.id)
        )
        .where(
            NutritionDiaryEntry.meal_date >= start_date,
            NutritionDiaryEntry.meal_date <= today
        )
        .group_by(NutritionDiaryEntry.meal_date)
    ).all()

    analysis_map = {
        str(day): int(count)
        for day, count in analysis_rows
    }

    diary_map = {
        str(day): int(count)
        for day, count in diary_rows
    }

    daily_activity = []

    for offset in range(days):
        day = start_date + timedelta(days=offset)
        key = day.isoformat()

        daily_activity.append({
            "date": key,
            "analyses": analysis_map.get(key, 0),
            "diary_entries": diary_map.get(key, 0)
        })

    food_count = func.count(AnalysisFood.id)

    top_food_rows = db.execute(
        select(
            AnalysisFood.food_name,
            food_count
        )
        .select_from(AnalysisFood)
        .join(
            AnalysisHistory,
            AnalysisHistory.id == AnalysisFood.analysis_id
        )
        .where(
            AnalysisHistory.created_at >= start_time,
            AnalysisHistory.created_at < end_time
        )
        .group_by(AnalysisFood.food_name)
        .order_by(
            food_count.desc(),
            AnalysisFood.food_name.asc()
        )
        .limit(10)
    ).all()

    top_foods = [
        {
            "food_name": name,
            "count": int(count)
        }
        for name, count in top_food_rows
    ]

    return {
        "status": "success",
        "period": {
            "days": days,
            "start_date": start_date,
            "end_date": today
        },
        "overview": {
            "total_users": total_users,
            "active_users": active_users,
            "locked_users": total_users - active_users,
            "admin_users": admin_users,
            "normal_users": total_users - admin_users,
            "total_analyses": total_analyses,
            "total_detected_foods": total_detected_foods,
            "total_diary_entries": total_diary_entries,
            "total_diary_foods": total_diary_foods,
            "users_with_goals": total_goals,
            "users_without_goals": total_users - total_goals,
            "goal_configuration_rate": round(
                total_goals / total_users * 100, 2
            ) if total_users else 0
        },
        "period_statistics": {
            "analyses": period_analyses,
            "diary_entries": period_diary_entries
        },
        "daily_activity": daily_activity,
        "top_foods": top_foods
    }


@router.get("/goals")
def get_admin_goals(
    search: str | None = Query(
        default=None, max_length=150
    ),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    statement = (
        select(NutritionGoal, User)
        .join(User, User.id == NutritionGoal.user_id)
    )

    if search and search.strip():
        keyword = f"%{search.strip()}%"

        statement = statement.where(
            or_(
                User.full_name.ilike(keyword),
                User.email.ilike(keyword)
            )
        )

    total = int(
        db.scalar(
            select(func.count()).select_from(
                statement.subquery()
            )
        ) or 0
    )

    rows = db.execute(
        statement
        .order_by(NutritionGoal.updated_at.desc(),
                  NutritionGoal.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()

    items = []

    for goal, user in rows:
        items.append({
            "user_id": user.id,
            "full_name": user.full_name,
            "email": user.email,
            "is_active": user.is_active,
            "goal": serialize_goal(goal)
        })

    return {
        "status": "success",
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (
            total + page_size - 1
        ) // page_size,
        "items": items
    }


@router.get("/goals/{user_id}")
def get_admin_goal_detail(
    user_id: int,
    meal_date: date | None = None,
    db: Session = Depends(get_db)
):
    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found."
        )

    selected_date = meal_date or today_vietnam()

    return {
        "status": "success",
        "user": {
            "id": user.id,
            "full_name": user.full_name,
            "email": user.email,
            "is_active": user.is_active
        },
        **calculate_goal_progress(
            db, user.id, selected_date
        )
    }
