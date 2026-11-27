from pathlib import Path
from ultralytics import YOLO

ROOT = Path(__file__).resolve().parent.parent

OLD_MODEL = ROOT / "runs/detect/foodcalorie_yolo11n/weights/best.pt"
NEW_MODEL = ROOT / "runs/detect/foodcalorie_finetune/weights/best.pt"

# Đổi thành ảnh chưa từng dùng để fine-tune
TEST_IMAGE = ROOT / "food.jpg"


def predict(model_path, name):
    model = YOLO(str(model_path))

    results = model.predict(
        source=str(TEST_IMAGE),
        imgsz=320,
        conf=0.25,
        save=True,
        project=str(ROOT / "runs/detect"),
        name=name,
        exist_ok=True
    )

    print(f"\n===== {name} =====")

    for result in results:
        for box in result.boxes:
            cls_id = int(box.cls[0])
            confidence = float(box.conf[0])

            print(
                f"{model.names[cls_id]:25s} "
                f"{confidence * 100:.2f}%"
            )


def main():
    predict(OLD_MODEL, "compare_old")
    predict(NEW_MODEL, "compare_finetune")


if __name__ == "__main__":
    main()