
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# Dữ liệu người dùng gửi khi đăng ký
class RegisterRequest(BaseModel):
    full_name: str = Field(
        min_length=2,
        max_length=100
    )
    email: EmailStr
    password: str = Field(
        min_length=8,
        max_length=128
    )


# Dữ liệu người dùng gửi khi đăng nhập
class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# Thông tin tài khoản trả về cho Frontend
class UserResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    role: Literal["admin", "user"]
    is_active: bool
    created_at: datetime
    avatar_path: str | None = None

    model_config = ConfigDict(from_attributes=True)


# Token JWT trả về sau khi đăng nhập
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# Admin thay đổi trạng thái tài khoản
class UpdateUserStatusRequest(BaseModel):
    is_active: bool

# Nguoi dung cap nhat ho va ten
class UpdateProfileRequest(BaseModel):
    full_name: str = Field(
        min_length=2,
        max_length=100
    )


# Nguoi dung doi mat khau
class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1)
    new_password: str = Field(min_length=8, max_length=128)


# Admin - thong ke lich su phan tich cua nguoi dung
class AdminUserStatisticsResponse(BaseModel):
    user_id: int
    total_analyses: int
    total_foods_detected: int
    total_calories: float
    last_analysis_at: datetime | None = None
