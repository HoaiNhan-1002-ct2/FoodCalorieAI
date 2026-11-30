from pathlib import Path
from ultralytics import YOLO
import csv
import torch

torch.set_num_threads(4)

image_path = Path(
    input("Nhap duong dan anh goc: ").strip().strip('"')
)

if not image_path.is_file():
    raise SystemExit("ERROR: Image not found")

output = Path("evaluation/detection_debug")
output.mkdir(parents=True, exist_ok=True)

models = {
    "YOLO11n": "models/foodcalorie_yolo11n_50classes_best.pt",
    "YOLO26n": "models/foodcalorie_yolo26n_50classes_best.pt",
}

configs = [
    (640, 0.25, 0.7),
    (640, 0.20, 0.7),
    (640, 0.15, 0.7),
    (640, 0.10, 0.7),
    (640, 0.05, 0.7),
    (640, 0.25, 0.5),
    (640, 0.25, 0.9),
    (800, 0.25, 0.7),
    (800, 0.15, 0.7),
    (960, 0.25, 0.7),
    (960, 0.15, 0.7),
]

rows = []

for name, path in models.items():

    model = YOLO(path)

    print(f"\n=== {name} ===")

    for imgsz, conf, iou in configs:

        result = model.predict(
            source=str(image_path),
            imgsz=imgsz,
            conf=conf,
            iou=iou,
            device="cpu",
            verbose=False
        )[0]

        foods = []

        for box in result.boxes:
            class_id = int(box.cls[0])
            score = float(box.conf[0])

            foods.append(
                f"{model.names[class_id]} ({score:.2%})"
            )

        food_text = ", ".join(foods)

        print(
            f"imgsz={imgsz} | "
            f"conf={conf} | "
            f"iou={iou} | "
            f"count={len(foods)} | "
            f"{food_text}"
        )

        rows.append({
            "model": name,
            "imgsz": imgsz,
            "confidence": conf,
            "iou": iou,
            "total_detected": len(foods),
            "foods": food_text,
        })

        filename = (
            f"{name}_{imgsz}_"
            f"conf{conf}_iou{iou}.jpg"
        )

        result.save(
            filename=str(output / filename)
        )

with (output / "debug_results.csv").open(
    "w", encoding="utf-8-sig", newline=""
) as f:

    writer = csv.DictWriter(
        f, fieldnames=list(rows[0].keys())
    )

    writer.writeheader()
    writer.writerows(rows)

print("\n=== DEBUG COMPLETED ===")
print("Total configurations:", len(rows))
print("Output:", output.resolve())
