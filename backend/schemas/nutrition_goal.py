from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field


class NutritionGoalRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    daily_calories: Decimal = Field(
        ge=0.01, le=10000,
        max_digits=10, decimal_places=2,
        allow_inf_nan=False
    )

    daily_protein: Decimal = Field(
        ge=0.01, le=1000,
        max_digits=10, decimal_places=2,
        allow_inf_nan=False
    )

    daily_carbs: Decimal = Field(
        ge=0.01, le=2000,
        max_digits=10, decimal_places=2,
        allow_inf_nan=False
    )

    daily_fat: Decimal = Field(
        ge=0.01, le=1000,
        max_digits=10, decimal_places=2,
        allow_inf_nan=False
    )
