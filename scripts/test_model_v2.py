
from ultralytics import YOLO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

model_path = ROOT / "models" / "foodcalorie_v2_best.pt"
image_path = ROOT / "test_images" / "food.jpg"

assert model_path.exists(), f"Không tìm thấy model: {model_path}"
assert image_path.exists(), f"Không tìm thấy ảnh: {image_path}"

model = YOLO(str(model_path))

results = model.predict(
    source=str(image_path),
    conf=0.25,
    imgsz=640,
    save=True,
    project=str(ROOT / "runs" / "detect"),
    name="test_foodcalorie_v2",
    exist_ok=True
)

for result in results:
    for box in result.boxes:
        class_id = int(box.cls[0])
        confidence = float(box.conf[0])
        name = model.names[class_id]

        print(f"Món ăn: {name} | Độ tin cậy: {confidence:.2%}")

print("Kiểm thử hoàn tất!")
