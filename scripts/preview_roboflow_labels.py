
from pathlib import Path
from collections import defaultdict
import random
import yaml
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "dataset_sources" / "viet_nam_foods_v3"
OUTPUT = ROOT / "dataset_reports" / "roboflow_previews"
OUTPUT.mkdir(parents=True, exist_ok=True)

with open(DATASET / "data.yaml", encoding="utf-8") as f:
    config = yaml.safe_load(f)

names = config["names"]
if isinstance(names, dict):
    names = {int(k): v for k, v in names.items()}
else:
    names = dict(enumerate(names))

# Four classes requiring semantic verification
TARGET_IDS = {16}
SAMPLES_PER_CLASS = 20
rng = random.Random(42)

images_dir = DATASET / "train" / "images"
labels_dir = DATASET / "train" / "labels"

candidates = defaultdict(list)

for label_file in sorted(labels_dir.glob("*.txt")):
    image_path = None

    for ext in (".jpg", ".jpeg", ".png", ".JPG", ".PNG"):
        candidate = images_dir / (label_file.stem + ext)
        if candidate.exists():
            image_path = candidate
            break

    if image_path is None:
        continue

    lines = label_file.read_text(
        encoding="utf-8"
    ).splitlines()

    class_ids = set()

    for line in lines:
        parts = line.strip().split()
        if len(parts) == 5:
            try:
                class_ids.add(int(parts[0]))
            except ValueError:
                continue

    for class_id in TARGET_IDS & class_ids:
        candidates[class_id].append(
            (image_path, label_file)
        )

for class_id in sorted(TARGET_IDS):
    samples = rng.sample(
        candidates[class_id],
        min(SAMPLES_PER_CLASS, len(candidates[class_id]))
    )

    for index, (image_path, label_path) in enumerate(samples, 1):
        image = cv2.imread(str(image_path))
        if image is None:
            continue

        height, width = image.shape[:2]

        for line in label_path.read_text(
            encoding="utf-8"
        ).splitlines():
            parts = line.strip().split()

            if len(parts) != 5:
                continue

            try:
                label_id = int(parts[0])
                x, y, w, h = map(float, parts[1:])
            except ValueError:
                continue

            if label_id != class_id:
                continue

            x1 = int((x - w / 2) * width)
            y1 = int((y - h / 2) * height)
            x2 = int((x + w / 2) * width)
            y2 = int((y + h / 2) * height)

            cv2.rectangle(
                image, (x1, y1), (x2, y2),
                (0, 255, 0), 2
            )

            cv2.putText(
                image,
                names[class_id],
                (max(0, x1), max(20, y1 - 5)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6, (0, 255, 0), 2
            )

        output_path = OUTPUT / (
            f"{class_id}_{names[class_id]}_{index:02d}.jpg"
        )
        cv2.imwrite(str(output_path), image)

    print(
        f"{names[class_id]}: "
        f"{len(samples)} preview images"
    )

print(f"\nSaved previews to: {OUTPUT}")
