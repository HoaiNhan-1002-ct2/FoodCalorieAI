
from fastapi import APIRouter, HTTPException

from backend.services.model_service import get_model, get_classes


router = APIRouter()


@router.get("/")
def home():
    return {
        "message": "Welcome to FoodCalorieAI API",
        "docs": "/docs"
    }


@router.get("/api/health")
def health():
    try:
        model = get_model()

        return {
            "status": "ok",
            "model_loaded": True,
            "total_classes": len(model.names)
        }

    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=f"Model unavailable: {error}"
        )


@router.get("/api/classes")
def classes():
    food_classes = get_classes()

    return {
        "total_classes": len(food_classes),
        "classes": food_classes
    }
