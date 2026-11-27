
from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


MealType = Literal[
    "breakfast",
    "lunch",
    "dinner",
    "snack",
]


class DiaryFoodInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    food_name: str = Field(
        min_length=1,
        max_length=150,
    )

    grams: float = Field(
        gt=0,
        le=100000,
        allow_inf_nan=False,
    )


class DiaryCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    meal_date: date

    meal_type: MealType

    notes: str | None = Field(
        default=None,
        max_length=2000,
    )

    foods: list[DiaryFoodInput] = Field(
        min_length=1,
        max_length=50,
    )


class DiaryUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    meal_date: date | None = None

    meal_type: MealType | None = None

    notes: str | None = Field(
        default=None,
        max_length=2000,
    )

    foods: list[DiaryFoodInput] | None = Field(
        default=None,
        min_length=1,
        max_length=50,
    )
