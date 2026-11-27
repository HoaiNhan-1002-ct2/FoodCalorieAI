from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.security import decode_access_token
from backend.models.user import User
from backend.services.analysis_service import save_analysis
from sqlalchemy import select

from io import BytesIO

from fastapi import APIRouter, UploadFile, File, HTTPException, Query
from PIL import Image, UnidentifiedImageError

from backend.services.model_service import predict_food
from backend.services.nutrition_service import calculate_nutrition
from backend.services.weight_service import weight_service
from backend.core.config import (
    ALLOWED_IMAGE_TYPES,
    MAX_IMAGE_SIZE,
    DEFAULT_CONFIDENCE,
)

router = APIRouter()


optional_bearer = HTTPBearer(auto_error=False)


def get_optional_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        optional_bearer
    ),
    db: Session = Depends(get_db),
) -> User | None:
    """
    Không có JWT: cho phép phân tích ảnh, không lưu lịch sử.
    Có JWT: xác thực và lấy tài khoản từ MySQL.
    """

    if credentials is None:
        return None

    try:
        payload = decode_access_token(credentials.credentials)

        if payload.get("type") != "access":
            raise ValueError("Sai loại token.")

        user_id = int(payload["sub"])

    except (ValueError, KeyError, TypeError):
        raise HTTPException(
            status_code=401,
            detail="Token không hợp lệ hoặc đã hết hạn."
        )

    user = db.scalar(
        select(User).where(User.id == user_id)
    )

    if user is None or not user.is_active:
        raise HTTPException(
            status_code=401,
            detail="Tài khoản không tồn tại hoặc đã bị vô hiệu hóa."
        )

    return user

# ============================================
# KIỂM TRA FILE ẢNH ĐẦU VÀO
# ============================================

async def read_image_file(file: UploadFile) -> bytes:
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Chỉ hỗ trợ ảnh JPG, PNG hoặc WEBP."
        )

    image_bytes = await file.read()

    if not image_bytes:
        raise HTTPException(
            status_code=400,
            detail="File ảnh rỗng."
        )

    if len(image_bytes) > MAX_IMAGE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Ảnh vượt quá giới hạn 10 MB."
        )

    return image_bytes


# ============================================
# API NHẬN DIỆN MÓN ĂN BẰNG YOLO
# ============================================

@router.post("/api/predict")
async def predict(
    file: UploadFile = File(...),
    confidence: float = Query(
        default=0.25,
        ge=0.01,
        le=1.0
    )
):
    image_bytes = await read_image_file(file)

    try:
        result = predict_food(
            image_bytes,
            confidence=confidence
        )

        return {
            "filename": file.filename,
            **result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# ============================================
# API NHẬN DIỆN + ƯỚC LƯỢNG DINH DƯỠNG
# ============================================

@router.post("/api/predict-nutrition")
async def predict_nutrition(
    file: UploadFile = File(...),
    grams: float | None = Query(
        default=None,
        gt=0,
        description=(
            "Khối lượng tổng (gram). "
            "Để trống để AI tự ước lượng."
        )
    ),
    confidence: float = Query(
        default=0.25,
        ge=0.01,
        le=1.0
    ),
    db: Session = Depends(get_db),
    current_user: User | None = Depends(
        get_optional_current_user
    ),
):
    image_bytes = await read_image_file(file)

    try:
        # 1. Nhận diện món ăn bằng YOLO
        prediction = predict_food(
            image_bytes,
            confidence=confidence
        )

        detected_foods = prediction.get("foods", [])
        total_detected = len(detected_foods)

        # 2. Chỉ ước lượng cân nặng khi có món ăn
        total_grams = None
        weight_source = None

        if total_detected > 0:
            if grams is None:
                image = Image.open(
                    BytesIO(image_bytes)
                ).convert("RGB")

                total_grams = weight_service.predict(image)
                weight_source = "ai"
            else:
                total_grams = round(grams, 2)
                weight_source = "manual"

    except (ValueError, UnidentifiedImageError) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    foods = []

    total_calories = 0.0
    total_protein = 0.0
    total_carbs = 0.0
    total_fat = 0.0

    nutrition_status = "not_calculated"

    # 3. Chỉ tính dinh dưỡng khi nhận diện đúng 1 món
    if total_detected == 1:
        food = detected_foods[0]

        nutrition = (
            calculate_nutrition(
                food_name=food["name"],
                grams=total_grams
            )
            if total_grams is not None and total_grams > 0
            else None
        )

        if nutrition is not None:
            total_calories = nutrition.get("calories", 0) or 0
            total_protein = nutrition.get("protein", 0) or 0
            total_carbs = nutrition.get("carbs", 0) or 0
            total_fat = nutrition.get("fat", 0) or 0

            nutrition_status = "calculated"
        else:
            nutrition_status = "nutrition_unavailable"

        foods.append({
            **food,
            "estimated_grams": total_grams,
            "nutrition": nutrition
        })

    else:
        for food in detected_foods:
            foods.append({
                **food,
                "estimated_grams": None,
                "nutrition": None
            })

        if total_detected > 1:
            nutrition_status = "multiple_foods_need_portions"
        else:
            nutrition_status = "no_food_detected"

    # 4. Đóng gói kết quả
    result = {
        "filename": file.filename,
        "total_detected": total_detected,
        "total_estimated_grams": total_grams,
        "weight_source": weight_source,
        "nutrition_status": nutrition_status,
        "foods": foods,
        "total_calories": (
            round(total_calories, 2)
            if nutrition_status == "calculated"
            else None
        ),
        "total_protein": (
            round(total_protein, 2)
            if nutrition_status == "calculated"
            else None
        ),
        "total_carbs": (
            round(total_carbs, 2)
            if nutrition_status == "calculated"
            else None
        ),
        "total_fat": (
            round(total_fat, 2)
            if nutrition_status == "calculated"
            else None
        ),
    }

    # 5. Lưu lịch sử nếu người dùng đã đăng nhập
    if current_user is not None:
        analysis = save_analysis(
            db=db,
            user_id=current_user.id,
            result=result,
        )

        result["analysis_id"] = analysis.id
        result["saved_to_history"] = True

        for food_result, saved_food in zip(
            result["foods"],
            analysis.foods
        ):
            food_result["food_id"] = saved_food.id
    else:
        result["analysis_id"] = None
        result["saved_to_history"] = False

    return result
