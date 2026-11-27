from backend.core.config import YOLO_MODEL_PATH
from functools import lru_cache

import cv2
import numpy as np
from ultralytics import YOLO

MODEL_PATH = YOLO_MODEL_PATH

@lru_cache(maxsize=1)
def get_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Không tìm thấy mô hình: {MODEL_PATH}"
        )

    return YOLO(str(MODEL_PATH))


def get_classes():
    model = get_model()

    return [
        {"id": int(class_id), "name": name}
        for class_id, name in model.names.items()
    ]


def predict_food(image_bytes: bytes, confidence: float = 0.25):
    image_array = np.frombuffer(image_bytes, dtype=np.uint8)

    image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

    if image is None:
        raise ValueError("Ảnh không hợp lệ hoặc không thể đọc.")

    height, width = image.shape[:2]

    model = get_model()

    results = model.predict(
        source=image,
        conf=confidence,
        imgsz=640,
        verbose=False
    )

    foods = []

    for result in results:
        for box in result.boxes:
            class_id = int(box.cls[0])
            score = float(box.conf[0])

            x1, y1, x2, y2 = box.xyxy[0].tolist()

            foods.append({
                "class_id": class_id,
                "name": model.names[class_id],
                "confidence": round(score, 4),
                "bbox": {
                    "x1": round(x1, 2),
                    "y1": round(y1, 2),
                    "x2": round(x2, 2),
                    "y2": round(y2, 2)
                }
            })

    return {
        "image_width": width,
        "image_height": height,
        "total_detected": len(foods),
        "foods": foods
    }
