from ultralytics import YOLO
import os

# =========================
# 1. Load model đã train
# =========================
MODEL_PATH = "runs/detect/foodcalorie_yolo11n/weights/best.pt"

model = YOLO(MODEL_PATH)

# =========================
# 2. Ảnh cần dự đoán
# =========================
IMAGE_PATH = "evaluation"

# =========================
# 3. Predict
# =========================
results = model.predict(
    source=IMAGE_PATH,
    conf=0.25,
    imgsz=640,
    save=True
)

# =========================
# 4. Đọc kết quả
# =========================
for result in results:

    print("\n===== KẾT QUẢ YOLO =====")

    boxes = result.boxes

    if boxes is None or len(boxes) == 0:
        print("Không phát hiện món ăn.")
        continue

    for box in boxes:

        class_id = int(box.cls[0])
        confidence = float(box.conf[0])

        class_name = model.names[class_id]

        x1, y1, x2, y2 = box.xyxy[0].tolist()

        print(f"Món ăn     : {class_name}")
        print(f"Confidence : {confidence:.2%}")
        print(
            f"Bounding box: "
            f"{x1:.0f}, {y1:.0f}, {x2:.0f}, {y2:.0f}"
        )
        print("-------------------------")

print("\nẢnh kết quả đã được YOLO lưu trong thư mục runs/detect/")