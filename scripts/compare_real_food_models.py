from pathlib import Path
from ultralytics import YOLO
import csv
import cv2
import numpy as np
import torch

torch.set_num_threads(4)

ROOT = Path(__file__).resolve().parents[1]

INPUT = ROOT / "test_images/multi_food_comparison"
OUTPUT = ROOT / "evaluation/multi_food_comparison"

OUTPUT.mkdir(parents=True, exist_ok=True)

models = {
    "YOLO11n": YOLO(str(
        ROOT / "models/foodcalorie_yolo11n_50classes_best.pt"
    )),
    "YOLO26n": YOLO(str(
        ROOT / "models/foodcalorie_yolo26n_50classes_best.pt"
    )),
}

extensions = {".jpg", ".jpeg", ".png", ".webp"}

images = sorted(
    p for p in INPUT.iterdir()
    if p.is_file() and p.suffix.lower() in extensions
)

if not images:
    raise SystemExit("ERROR: No test images")

rows = []

print("=== REAL FOOD COMPARISON ===")
print("Total images:", len(images))

for index, path in enumerate(images, 1):

    image = cv2.imdecode(
        np.fromfile(str(path), dtype=np.uint8),
        cv2.IMREAD_COLOR
    )

    if image is None:
        print("Cannot read:", path.name)
        continue

    print(f"\n=== IMAGE {index}: {path.name} ===")

    row = {
        "image_id": index,
        "image": path.name,
        "expected_foods": "",
    }

    panels = []

    for name, model in models.items():

        result = model.predict(
            source=image.copy(),
            imgsz=640,
            conf=0.25,
            iou=0.7,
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
            f"{name}: {len(foods)} foods | {food_text}"
        )

        row[f"{name}_count"] = len(foods)
        row[f"{name}_foods"] = food_text
        row[f"{name}_TP"] = ""
        row[f"{name}_FP"] = ""
        row[f"{name}_FN"] = ""

        panel = result.plot()

        h, w = panel.shape[:2]

        panel = cv2.resize(
            panel,
            (int(w * 420 / h), 420)
        )

        panel = cv2.copyMakeBorder(
            panel, 45, 0, 0, 0,
            cv2.BORDER_CONSTANT,
            value=(35, 35, 35)
        )

        cv2.putText(
            panel,
            f"{name} - {len(foods)} foods",
            (12, 29),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        panels.append(panel)

    comparison = cv2.hconcat(panels)

    output_path = OUTPUT / f"comparison_{index:02d}.jpg"

    success, encoded = cv2.imencode(".jpg", comparison)

    if success:
        encoded.tofile(str(output_path))

    rows.append(row)

if not rows:
    raise SystemExit("ERROR: No valid images")

csv_path = OUTPUT / "real_food_comparison.csv"

with csv_path.open(
    "w", encoding="utf-8-sig", newline=""
) as f:

    writer = csv.DictWriter(
        f, fieldnames=list(rows[0].keys())
    )

    writer.writeheader()
    writer.writerows(rows)

print("\n=== COMPLETED ===")
print("Images processed:", len(rows))
print("Output:", OUTPUT)
print("CSV:", csv_path)
