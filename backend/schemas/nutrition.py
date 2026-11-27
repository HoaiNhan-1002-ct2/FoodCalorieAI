
from pydantic import BaseModel, Field


class NutritionRequest(BaseModel):
    food_name: str
    grams: float = Field(
        gt=0,
        description="Khối lượng món ăn (gram)"
    )


class FoodPortion(BaseModel):
    food_name: str = Field(min_length=1)
    grams: float = Field(gt=0, le=100000)


class MultipleNutritionRequest(BaseModel):
    foods: list[FoodPortion] = Field(
        min_length=1,
        max_length=100
    )


class AnalysisFoodPortion(BaseModel):
    food_id: int = Field(gt=0)
    grams: float = Field(gt=0, le=100000)


class UpdateAnalysisPortionsRequest(BaseModel):
    foods: list[AnalysisFoodPortion] = Field(
        min_length=1,
        max_length=100
    )
