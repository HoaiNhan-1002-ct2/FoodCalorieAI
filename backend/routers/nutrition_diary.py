
from datetime import date
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.models.user import User
from backend.models.nutrition_diary import (
    NutritionDiaryEntry,
    NutritionDiaryFood,
)
from backend.routers.auth import get_current_user
from backend.schemas.nutrition_diary import (
    DiaryCreateRequest,
    DiaryUpdateRequest,
)
from backend.services.nutrition_service import calculate_nutrition


router = APIRouter(
    prefix="/api/diary",
    tags=["Nutrition Diary"],
)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_diary_entry(
    request: DiaryCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # 1. Tinh dinh duong tren server
    calculated_foods = []

    for item in request.foods:
        nutrition = calculate_nutrition(
            food_name=item.food_name,
            grams=item.grams,
        )

        if nutrition is None:
            raise HTTPException(
                status_code=422,
                detail=(
                    "Chưa có dữ liệu dinh dưỡng cho món: "
                    + item.food_name
                ),
            )

        calculated_foods.append({
            "food_name": item.food_name,
            "grams": round(item.grams, 2),
            "calories": nutrition["calories"],
            "protein": nutrition["protein"],
            "carbs": nutrition["carbs"],
            "fat": nutrition["fat"],
        })

    # 2. Tao ban ghi bua an
    entry = NutritionDiaryEntry(
        user_id=current_user.id,
        meal_date=request.meal_date,
        meal_type=request.meal_type,
        notes=request.notes,
    )

    # 3. Tao danh sach mon an
    for food in calculated_foods:
        entry.foods.append(
            NutritionDiaryFood(**food)
        )

    # 4. Luu vao MySQL
    try:
        db.add(entry)
        db.commit()
        db.refresh(entry)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Không thể lưu nhật ký dinh dưỡng.",
        )

    # 5. Tra ve ket qua
    return {
        "status": "success",
        "message": "Đã lưu bữa ăn vào nhật ký.",
        "id": entry.id,
        "meal_date": entry.meal_date,
        "meal_type": entry.meal_type,
        "notes": entry.notes,
        "total_foods": len(calculated_foods),
        "total_calories": round(
            sum(f["calories"] for f in calculated_foods), 2
        ),
        "total_protein": round(
            sum(f["protein"] for f in calculated_foods), 2
        ),
        "total_carbs": round(
            sum(f["carbs"] for f in calculated_foods), 2
        ),
        "total_fat": round(
            sum(f["fat"] for f in calculated_foods), 2
        ),
        "foods": calculated_foods,
    }


# XEM NHAT KY THEO NGAY
@router.get("")
def get_diary_entries(
    meal_date: date,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    statement = (
        select(NutritionDiaryEntry)
        .where(
            NutritionDiaryEntry.user_id == current_user.id,
            NutritionDiaryEntry.meal_date == meal_date,
        )
        .options(
            selectinload(NutritionDiaryEntry.foods)
        )
        .order_by(
            NutritionDiaryEntry.created_at.desc(),
            NutritionDiaryEntry.id.desc(),
        )
    )

    entries = db.scalars(statement).all()

    results = []

    for entry in entries:
        foods = [
            {
                "id": food.id,
                "food_name": food.food_name,
                "grams": float(food.grams),
                "calories": float(food.calories),
                "protein": float(food.protein),
                "carbs": float(food.carbs),
                "fat": float(food.fat),
            }
            for food in entry.foods
        ]

        results.append({
            "id": entry.id,
            "meal_date": entry.meal_date,
            "meal_type": entry.meal_type,
            "notes": entry.notes,
            "created_at": entry.created_at,
            "total_foods": len(foods),
            "total_calories": round(
                sum(f["calories"] for f in foods), 2
            ),
            "total_protein": round(
                sum(f["protein"] for f in foods), 2
            ),
            "total_carbs": round(
                sum(f["carbs"] for f in foods), 2
            ),
            "total_fat": round(
                sum(f["fat"] for f in foods), 2
            ),
            "foods": foods,
        })

    return {
        "status": "success",
        "meal_date": meal_date,
        "total_entries": len(results),
        "entries": results,
    }


# TONG HOP DINH DUONG THEO NGAY
@router.get("/summary")
def get_diary_summary(
    meal_date: date,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    statement = (
        select(NutritionDiaryEntry)
        .where(
            NutritionDiaryEntry.user_id == current_user.id,
            NutritionDiaryEntry.meal_date == meal_date,
        )
        .options(
            selectinload(NutritionDiaryEntry.foods)
        )
    )

    entries = db.scalars(statement).all()

    summary = {
        "total_entries": len(entries),
        "total_foods": 0,
        "total_calories": 0.0,
        "total_protein": 0.0,
        "total_carbs": 0.0,
        "total_fat": 0.0,
    }

    meal_types = {
        "breakfast": {
            "total_entries": 0,
            "total_calories": 0.0,
        },
        "lunch": {
            "total_entries": 0,
            "total_calories": 0.0,
        },
        "dinner": {
            "total_entries": 0,
            "total_calories": 0.0,
        },
        "snack": {
            "total_entries": 0,
            "total_calories": 0.0,
        },
    }

    for entry in entries:
        meal = meal_types[entry.meal_type]
        meal["total_entries"] += 1

        for food in entry.foods:
            calories = float(food.calories)
            protein = float(food.protein)
            carbs = float(food.carbs)
            fat = float(food.fat)

            summary["total_foods"] += 1
            summary["total_calories"] += calories
            summary["total_protein"] += protein
            summary["total_carbs"] += carbs
            summary["total_fat"] += fat

            meal["total_calories"] += calories

    for key in [
        "total_calories",
        "total_protein",
        "total_carbs",
        "total_fat",
    ]:
        summary[key] = round(summary[key], 2)

    for meal in meal_types.values():
        meal["total_calories"] = round(
            meal["total_calories"], 2
        )

    return {
        "status": "success",
        "meal_date": meal_date,
        "summary": summary,
        "meal_types": meal_types,
    }


# XEM CHI TIET BUA AN
@router.get("/{entry_id}")
def get_diary_entry_detail(
    entry_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Chi lay bua an thuoc tai khoan dang nhap
    statement = (
        select(NutritionDiaryEntry)
        .where(
            NutritionDiaryEntry.id == entry_id,
            NutritionDiaryEntry.user_id == current_user.id,
        )
        .options(
            selectinload(NutritionDiaryEntry.foods)
        )
    )

    entry = db.scalar(statement)

    if entry is None:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy bữa ăn.",
        )

    foods = [
        {
            "id": food.id,
            "food_name": food.food_name,
            "grams": float(food.grams),
            "calories": float(food.calories),
            "protein": float(food.protein),
            "carbs": float(food.carbs),
            "fat": float(food.fat),
        }
        for food in entry.foods
    ]

    return {
        "status": "success",
        "entry": {
            "id": entry.id,
            "meal_date": entry.meal_date,
            "meal_type": entry.meal_type,
            "notes": entry.notes,
            "created_at": entry.created_at,
            "total_foods": len(foods),
            "total_calories": round(
                sum(food["calories"] for food in foods), 2
            ),
            "total_protein": round(
                sum(food["protein"] for food in foods), 2
            ),
            "total_carbs": round(
                sum(food["carbs"] for food in foods), 2
            ),
            "total_fat": round(
                sum(food["fat"] for food in foods), 2
            ),
            "foods": foods,
        },
    }


# CHINH SUA BUA AN
@router.patch("/{entry_id}")
def update_diary_entry(
    entry_id: int,
    request: DiaryUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    statement = (
        select(NutritionDiaryEntry)
        .where(
            NutritionDiaryEntry.id == entry_id,
            NutritionDiaryEntry.user_id == current_user.id,
        )
        .options(
            selectinload(NutritionDiaryEntry.foods)
        )
    )

    entry = db.scalar(statement)

    if entry is None:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy bữa ăn.",
        )

    updated_fields = request.model_fields_set

    if "meal_date" in updated_fields:
        if request.meal_date is None:
            raise HTTPException(
                status_code=422,
                detail="Ngày ăn không được để trống.",
            )
        entry.meal_date = request.meal_date

    if "meal_type" in updated_fields:
        if request.meal_type is None:
            raise HTTPException(
                status_code=422,
                detail="Loại bữa ăn không được để trống.",
            )
        entry.meal_type = request.meal_type

    if "notes" in updated_fields:
        entry.notes = request.notes

    if "foods" in updated_fields:
        if not request.foods:
            raise HTTPException(
                status_code=422,
                detail="Bữa ăn phải có ít nhất một món.",
            )

        new_foods = []

        for item in request.foods:
            nutrition = calculate_nutrition(
                food_name=item.food_name,
                grams=item.grams,
            )

            if nutrition is None:
                raise HTTPException(
                    status_code=422,
                    detail=(
                        "Chưa có dữ liệu dinh dưỡng cho món: "
                        + item.food_name
                    ),
                )

            new_foods.append(
                NutritionDiaryFood(
                    food_name=item.food_name,
                    grams=round(item.grams, 2),
                    calories=nutrition["calories"],
                    protein=nutrition["protein"],
                    carbs=nutrition["carbs"],
                    fat=nutrition["fat"],
                )
            )

        entry.foods = new_foods

    try:
        db.commit()
        db.refresh(entry)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Không thể cập nhật bữa ăn.",
        )

    foods = [
        {
            "id": food.id,
            "food_name": food.food_name,
            "grams": float(food.grams),
            "calories": float(food.calories),
            "protein": float(food.protein),
            "carbs": float(food.carbs),
            "fat": float(food.fat),
        }
        for food in entry.foods
    ]

    return {
        "status": "success",
        "message": "Đã cập nhật bữa ăn.",
        "entry": {
            "id": entry.id,
            "meal_date": entry.meal_date,
            "meal_type": entry.meal_type,
            "notes": entry.notes,
            "total_foods": len(foods),
            "total_calories": round(
                sum(f["calories"] for f in foods), 2
            ),
            "total_protein": round(
                sum(f["protein"] for f in foods), 2
            ),
            "total_carbs": round(
                sum(f["carbs"] for f in foods), 2
            ),
            "total_fat": round(
                sum(f["fat"] for f in foods), 2
            ),
            "foods": foods,
        },
    }


# XOA BUA AN
@router.delete("/{entry_id}")
def delete_diary_entry(
    entry_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    statement = (
        select(NutritionDiaryEntry)
        .where(
            NutritionDiaryEntry.id == entry_id,
            NutritionDiaryEntry.user_id == current_user.id,
        )
    )

    entry = db.scalar(statement)

    if entry is None:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy bữa ăn.",
        )

    try:
        db.delete(entry)
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Không thể xóa bữa ăn.",
        )

    return {
        "status": "success",
        "message": "Đã xóa bữa ăn khỏi nhật ký.",
        "deleted_entry_id": entry_id,
    }
