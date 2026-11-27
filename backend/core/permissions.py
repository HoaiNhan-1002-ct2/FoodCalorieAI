
from fastapi import Depends, HTTPException, status

from backend.models.user import User
from backend.routers.auth import get_current_user


def require_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Chỉ cho phép tài khoản có quyền admin truy cập.
    """

    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn không có quyền Admin.",
        )

    return current_user
