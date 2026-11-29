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
from PIL import Image, ImageOps, UnidentifiedImageError

from backend.services.model_service import predict_food
from backend.services.nutrition_service import calculate_nutrition
from backend.services.portion_estimation_service import estimate_food_portions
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

        # 2. Automatic portion estimation
        total_grams = None
        weight_source = None
        food_grams = []

        if total_detected > 0:
            with Image.open(BytesIO(image_bytes)) as original:
                image = ImageOps.exif_transpose(
                    original
                ).convert("RGB")

            if image.size != (
                prediction["image_width"],
                prediction["image_height"]
            ):
                raise ValueError(
                    "Image dimensions do not match detection."
                )

            portion_result = estimate_food_portions(
                image=image,
                detected_foods=detected_foods
            )

            total_grams = portion_result["total_grams"]
            food_grams = portion_result["food_grams"]
            weight_source = portion_result["weight_source"]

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

    # 3. Automatic nutrition calculation
    if total_detected == 0:
        nutrition_status = "no_food_detected"

    else:
        nutrition_status = "calculated"

        for food, estimated_grams in zip(
            detected_foods,
            food_grams,
            strict=True
        ):
            nutrition = calculate_nutrition(
                food_name=food["name"],
                grams=estimated_grams
            )

            if nutrition is None:
                nutrition_status = "nutrition_unavailable"

            else:
                total_calories += nutrition["calories"]
                total_protein += nutrition["protein"]
                total_carbs += nutrition["carbs"]
                total_fat += nutrition["fat"]

            foods.append({
                **food,
                "estimated_grams": estimated_grams,
                "nutrition": nutrition
            })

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
