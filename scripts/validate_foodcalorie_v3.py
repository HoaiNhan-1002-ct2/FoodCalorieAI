
from pathlib import Path
from collections import Counter
import yaml

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "dataset" / "foodcalorie_v3"

with open(DATASET / "data.yaml", encoding="utf-8") as f:
    config = yaml.safe_load(f)

names = config["names"]
if isinstance(names, dict):
    names = [names.get(i, names.get(str(i))) for i in range(len(names))]

nc = config["nc"]
assert nc == 50, f"Expected 50 classes, got {nc}"
assert len(names) == nc, "Class count mismatch"

splits = ("train", "val", "test")
image_extensions = {".jpg", ".jpeg", ".png", ".webp"}

total_errors = []
class_counts = Counter()
image_counts = {}

for split in splits:
    images_dir = DATASET / "images" / split
    labels_dir = DATASET / "labels" / split

    images = sorted(
        p for p in images_dir.iterdir()
        if p.suffix.lower() in image_extensions
    )

    labels = list(labels_dir.glob("*.txt"))
    image_counts[split] = len(images)

    image_stems = {p.stem for p in images}
    label_stems = {p.stem for p in labels}

    for stem in image_stems - label_stems:
        total_errors.append(f"{split}: missing label {stem}")

    for stem in label_stems - image_stems:
        total_errors.append(f"{split}: orphan label {stem}")

    split_boxes = 0

    for label_file in labels:
        for line_number, line in enumerate(
            label_file.read_text(encoding="utf-8").splitlines(), 1
        ):
            parts = line.strip().split()
            if not parts:
                continue

            try:
                if len(parts) != 5:
                    raise ValueError("Expected 5 values")

                class_id = int(parts[0])
                x, y, w, h = map(float, parts[1:])

                if not 0 <= class_id < nc:
                    raise ValueError("Class ID out of range")

                if not all(0 <= v <= 1 for v in (x, y, w, h)):
                    raise ValueError("Coordinate out of range")

                if w <= 0 or h <= 0:
                    raise ValueError("Invalid box dimensions")

                if (
                    x - w / 2 < -1e-6
                    or x + w / 2 > 1 + 1e-6
                    or y - h / 2 < -1e-6
                    or y + h / 2 > 1 + 1e-6
                ):
                    raise ValueError("Box outside image")

                class_counts[class_id] += 1
                split_boxes += 1

            except ValueError as exc:
                total_errors.append(
                    f"{label_file}:{line_number} - {exc}"
                )

    print(
        f"{split}: {len(images)} images, "
        f"{len(labels)} labels, {split_boxes} boxes"
    )

print("\n=== CLASS DISTRIBUTION ===")
print(f"{'ID':<4} {'Class':<35} {'Boxes':>7}")

for class_id, name in enumerate(names):
    print(
        f"{class_id:<4} {name:<35} "
        f"{class_counts[class_id]:>7}"
    )

print(f"\nTotal errors: {len(total_errors)}")

for error in total_errors[:30]:
    print(error)

if total_errors:
    raise SystemExit("Validation failed")
else:
    print("Dataset structure and YOLO labels: OK")
