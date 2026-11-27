from pathlib import Path
from collections import Counter
import math

DATASET = Path("dataset/foodcalorie_v2")
NUM_CLASSES = 34
SPLITS = ("train", "val", "test")
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

class_counts = Counter()
total_errors = 0

for split in SPLITS:
    image_dir = DATASET / "images" / split
    label_dir = DATASET / "labels" / split

    print(f"\n========== {split.upper()} ==========")

    if not image_dir.is_dir() or not label_dir.is_dir():
        print("ERROR: Missing images or labels directory")
        total_errors += 1
        continue

    images = {
        p.stem: p
        for p in image_dir.iterdir()
        if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS
    }

    labels = {
        p.stem: p
        for p in label_dir.glob("*.txt")
    }

    missing_labels = set(images) - set(labels)
    missing_images = set(labels) - set(images)

    empty_labels = 0
    invalid_labels = 0
    valid_boxes = 0

    for stem, label_path in labels.items():
        lines = label_path.read_text(
            encoding="utf-8-sig"
        ).splitlines()

        if not any(line.strip() for line in lines):
            empty_labels += 1
            continue

        for line_number, line in enumerate(lines, start=1):
            if not line.strip():
                continue

            parts = line.split()

            try:
                if len(parts) != 5:
                    raise ValueError("Expected 5 values")

                class_value = float(parts[0])
                if not math.isfinite(class_value) or not class_value.is_integer():
                    raise ValueError("Invalid class ID")

                class_id = int(class_value)
                x, y, w, h = map(float, parts[1:])

                if not 0 <= class_id < NUM_CLASSES:
                    raise ValueError("Class ID out of range")

                if not all(math.isfinite(v) for v in (x, y, w, h)):
                    raise ValueError("Non-finite coordinate")

                if not (0 <= x <= 1 and 0 <= y <= 1):
                    raise ValueError("Center outside image")

                if not (0 < w <= 1 and 0 < h <= 1):
                    raise ValueError("Invalid box size")

                eps = 1e-5
                if (
                    x - w / 2 < -eps
                    or x + w / 2 > 1 + eps
                    or y - h / 2 < -eps
                    or y + h / 2 > 1 + eps
                ):
                    raise ValueError("Box exceeds image bounds")

                class_counts[class_id] += 1
                valid_boxes += 1

            except (ValueError, OverflowError) as exc:
                invalid_labels += 1

                if invalid_labels <= 10:
                    print(
                        f"INVALID: {label_path.name}, "
                        f"line {line_number}: {exc}"
                    )

    errors = (
        len(missing_labels)
        + len(missing_images)
        + invalid_labels
    )
    total_errors += errors

    print("Images:", len(images))
    print("Labels:", len(labels))
    print("Missing labels:", len(missing_labels))
    print("Missing images:", len(missing_images))
    print("Empty labels:", empty_labels)
    print("Invalid label lines:", invalid_labels)
    print("Valid bounding boxes:", valid_boxes)

print("\n========== CLASS DISTRIBUTION ==========")

for class_id in range(NUM_CLASSES):
    print(
        f"Class {class_id:02d}: "
        f"{class_counts[class_id]} boxes"
    )

print("\n========== FINAL RESULT ==========")
print("Total errors:", total_errors)

if total_errors == 0:
    print("PASS: No structural label errors detected")
else:
    print("WARNING: Dataset contains structural errors")