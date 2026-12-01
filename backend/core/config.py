from dotenv import load_dotenv
import os

from pathlib import Path


# ============================================
# ĐƯỜNG DẪN GỐC DỰ ÁN
# ============================================

BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")


# ============================================
# THƯ MỤC DỮ LIỆU VÀ MÔ HÌNH
# ============================================

MODELS_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data"


# ============================================
# ĐƯỜNG DẪN CÁC MÔ HÌNH AI
# ============================================

YOLO_MODEL_PATH = (
    MODELS_DIR / "foodcalorie_yolo26n_50classes_best.pt"
)

WEIGHT_MODEL_PATH = (
    MODELS_DIR / "efficientnet_b0_weight_v2_best.pth"
)

RESNET18_WEIGHT_MODEL_PATH = (
    MODELS_DIR / "resnet18_weight_best.pth"
)


# ============================================
# DỮ LIỆU DINH DƯỠNG
# ============================================

NUTRITION_CSV_PATH = (
    DATA_DIR / "nutrition.csv"
)


# ============================================
# CẤU HÌNH API
# ============================================

ALLOWED_ORIGINS = [
    origin.strip().rstrip("/")
    for origin in os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if origin.strip()
]

ALLOWED_IMAGE_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
}

MAX_IMAGE_SIZE = 10 * 1024 * 1024

DEFAULT_CONFIDENCE = 0.25
