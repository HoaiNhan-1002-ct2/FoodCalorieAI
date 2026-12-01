
from io import BytesIO
from pathlib import Path
from uuid import uuid4

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile,
)
from fastapi.responses import FileResponse
from PIL import Image, ImageOps, UnidentifiedImageError
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from backend.core.config import BASE_DIR
from backend.core.database import get_db
from backend.models.user import User
from backend.models.analysis import AnalysisHistory
from backend.models.nutrition_diary import NutritionDiaryEntry
from backend.models.nutrition_goal import NutritionGoal
from backend.routers.auth import get_current_user
from backend.schemas.auth import UserResponse


router = APIRouter(
    prefix="/api/auth",
    tags=["Personal Profile"],
)

AVATAR_DIR = BASE_DIR / "uploads" / "avatars"
MAX_AVATAR_SIZE = 5 * 1024 * 1024

ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}

AVATAR_DIR.mkdir(parents=True, exist_ok=True)


def remove_avatar_file(avatar_path):
    if not avatar_path:
        return

    filename = Path(avatar_path).name
    path = AVATAR_DIR / filename

    try:
        path.unlink(missing_ok=True)
    except OSError:
        pass


# ==========================================
# CAP NHAT ANH DAI DIEN
# ==========================================

@router.post(
    "/me/avatar",
    response_model=UserResponse,
)
def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    content = file.file.read(MAX_AVATAR_SIZE + 1)

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Ảnh không có dữ liệu.",
        )

    if len(content) > MAX_AVATAR_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Ảnh đại diện không được vượt quá 5 MB.",
        )

    try:
        with Image.open(BytesIO(content)) as original:
            if original.format not in ALLOWED_FORMATS:
                raise ValueError("Unsupported format")

            if original.width * original.height > 25_000_000:
                raise ValueError("Image too large")

            image = ImageOps.exif_transpose(original)
            image = image.convert("RGB")

            image = ImageOps.fit(
                image,
                (512, 512),
                method=Image.Resampling.LANCZOS,
            )

    except (
        UnidentifiedImageError,
        Image.DecompressionBombError,
        OSError,
        ValueError,
    ):
        raise HTTPException(
            status_code=400,
            detail="Ảnh không hợp lệ. Chỉ hỗ trợ JPG, PNG và WEBP.",
        )

    filename = f"{uuid4().hex}.jpg"
    new_path = AVATAR_DIR / filename
    old_avatar = current_user.avatar_path

    try:
        image.save(
            new_path,
            format="JPEG",
            quality=90,
            optimize=True,
        )

        current_user.avatar_path = filename
        db.commit()

    except Exception:
        db.rollback()
        remove_avatar_file(filename)

        raise HTTPException(
            status_code=500,
            detail="Không thể lưu ảnh đại diện.",
        )

    remove_avatar_file(old_avatar)

    db.refresh(current_user)

    return current_user


# ==========================================
# LAY ANH DAI DIEN CUA TAI KHOAN HIEN TAI
# ==========================================

@router.get("/me/avatar")
def get_avatar(
    current_user: User = Depends(get_current_user),
):
    if not current_user.avatar_path:
        raise HTTPException(
            status_code=404,
            detail="Chưa có ảnh đại diện.",
        )

    path = AVATAR_DIR / Path(current_user.avatar_path).name

    if not path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy ảnh đại diện.",
        )

    return FileResponse(
        path,
        media_type="image/jpeg",
        headers={"Cache-Control": "private, no-store"},
    )


# ==========================================
# XOA ANH DAI DIEN
# ==========================================

@router.delete(
    "/me/avatar",
    response_model=UserResponse,
)
def delete_avatar(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    old_avatar = current_user.avatar_path
    current_user.avatar_path = None

    try:
        db.commit()
    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Không thể xóa ảnh đại diện.",
        )

    remove_avatar_file(old_avatar)

    db.refresh(current_user)

    return current_user


# ==========================================
# THONG KE CA NHAN
# ==========================================

@router.get("/me/statistics")
def get_profile_statistics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user_id = current_user.id

    analysis_count, detected_foods = db.execute(
        select(
            func.count(AnalysisHistory.id),
            func.coalesce(
                func.sum(AnalysisHistory.total_detected),
                0,
            ),
        ).where(
            AnalysisHistory.user_id == user_id
        )
    ).one()

    diary_count = db.scalar(
        select(
            func.count(NutritionDiaryEntry.id)
        ).where(
            NutritionDiaryEntry.user_id == user_id
        )
    )

    goal = db.scalar(
        select(NutritionGoal).where(
            NutritionGoal.user_id == user_id
        )
    )

    return {
        "status": "success",
        "total_analyses": int(analysis_count or 0),
        "total_detected_foods": int(detected_foods or 0),
        "total_diary_entries": int(diary_count or 0),
        "has_nutrition_goal": goal is not None,
    }
