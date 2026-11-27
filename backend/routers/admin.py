
from fastapi import HTTPException, status

from backend.schemas.auth import UpdateUserStatusRequest

from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.permissions import require_admin
from backend.models.user import User
from backend.schemas.auth import UserResponse

from sqlalchemy import func
from backend.models.analysis import AnalysisHistory
from backend.schemas.auth import AdminUserStatisticsResponse


router = APIRouter(
    prefix="/api/admin",
    tags=["Admin"],
    dependencies=[Depends(require_admin)],
)

# ADMIN - DANH SÁCH NGƯỜI DÙNG
@router.get(
    "/users",
    response_model=list[UserResponse],
)

@router.get(
    "/users",
    response_model=list[UserResponse],
)

@router.get(
    "/users",
    response_model=list[UserResponse],
)
def get_all_users(
    search: str | None = Query(
        default=None,
        max_length=150,
        description="Tim theo ho ten hoac email",
    ),
    role: str | None = Query(
        default=None,
        pattern="^(admin|user)$",
        description="Loc theo vai tro",
    ),
    is_active: bool | None = Query(
        default=None,
        description="Loc theo trang thai tai khoan",
    ),
    db: Session = Depends(get_db),
):
    query = select(User)

    # Tim kiem theo ho ten hoac email
    if search and search.strip():
        keyword = f"%{search.strip()}%"

        query = query.where(
            or_(
                User.full_name.ilike(keyword),
                User.email.ilike(keyword),
            )
        )

    # Loc theo vai tro
    if role is not None:
        query = query.where(User.role == role)

    # Loc theo trang thai
    if is_active is not None:
        query = query.where(
            User.is_active == is_active
        )

    users = db.scalars(
        query.order_by(User.id.desc())
    ).all()

    return users

# ADMIN - XEM CHI TIET NGUOI DUNG
@router.get(
    "/users/{user_id}",
    response_model=UserResponse,
)
def get_user_detail(
    user_id: int,
    db: Session = Depends(get_db),
):
    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Khong tim thay tai khoan.",
        )

    return user

# ADMIN - THONG KE LICH SU PHAN TICH
@router.get(
    "/users/{user_id}/statistics",
    response_model=AdminUserStatisticsResponse,
)
def get_user_statistics(
    user_id: int,
    db: Session = Depends(get_db),
):
    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Khong tim thay tai khoan.",
        )

    stats = db.execute(
        select(
            func.count(AnalysisHistory.id),
            func.coalesce(
                func.sum(AnalysisHistory.total_detected),
                0,
            ),
            func.coalesce(
                func.sum(AnalysisHistory.total_calories),
                0,
            ),
            func.max(AnalysisHistory.created_at),
        ).where(
            AnalysisHistory.user_id == user_id
        )
    ).one()

    return AdminUserStatisticsResponse(
        user_id=user_id,
        total_analyses=int(stats[0]),
        total_foods_detected=int(stats[1]),
        total_calories=float(stats[2]),
        last_analysis_at=stats[3],
    )

# ADMIN - KHÓA / MỞ KHÓA TÀI KHOẢN
@router.patch(
    "/users/{user_id}/status",
    response_model=UserResponse,
)
def update_user_status(
    user_id: int,
    data: UpdateUserStatusRequest,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
):
    # Kiểm tra tài khoản cần cập nhật
    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy tài khoản.",
        )

    # Không cho phép Admin tự khóa chính mình
    if user.id == current_admin.id and not data.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin không thể tự khóa tài khoản của mình.",
        )

    # Không cho phép thay đổi trạng thái tài khoản Admin
    if user.role == "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Không được thay đổi trạng thái tài khoản Admin.",
        )

    # Cập nhật trạng thái
    user.is_active = data.is_active

    db.commit()
    db.refresh(user)

    return user
