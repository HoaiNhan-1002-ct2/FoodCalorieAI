
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.core.config import ALLOWED_ORIGINS

from backend.routers.admin import router as admin_router
from backend.routers.system import router as system_router
from backend.routers.nutrition import router as nutrition_router
from backend.routers.prediction import router as prediction_router
from backend.routers.auth import router as auth_router
from backend.routers.profile import router as profile_router
from backend.routers.history import router as history_router
from backend.routers.portion import router as portion_router
from backend.routers.nutrition_diary import router as diary_router
from backend.routers.foods import router as foods_router
from backend.routers.nutrition_goal import router as nutrition_goal_router
from backend.routers.admin_statistics import router as admin_statistics_router

# ============================================
# KHỞI TẠO FASTAPI
# ============================================

app = FastAPI(
    title="FoodCalorieAI API",
    description="API nhận diện món ăn bằng YOLO26n and EfficientNet-B0",
    version="1.0.0"
)


# ============================================
# CẤU HÌNH CORS CHO REACT
# ============================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# ============================================
# ĐĂNG KÝ CÁC ROUTER
# ============================================

app.include_router(system_router)
app.include_router(nutrition_router)
app.include_router(prediction_router)
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(history_router)
app.include_router(portion_router)
app.include_router(diary_router)
app.include_router(foods_router)
app.include_router(nutrition_goal_router)
app.include_router(admin_statistics_router)
app.include_router(profile_router)
