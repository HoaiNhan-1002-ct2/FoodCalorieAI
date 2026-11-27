
from pathlib import Path
from collections import Counter
import csv
import yaml

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "dataset" / "foodcalorie_v2"
YAML_FILE = DATASET / "data.yaml"

with open(YAML_FILE, "r", encoding="utf-8") as f:
    config = yaml.safe_load(f)

names = config["names"]

if isinstance(names, list):
    names = dict(enumerate(names))
else:
    names = {int(k): v for k, v in names.items()}

num_classes = len(names)
splits = ["train", "val", "test"]

counts = {
    split: Counter()
    for split in splits
}

image_counts = {}
invalid_labels = []

for split in splits:
    labels_dir = DATASET / "labels" / split
    images_dir = DATASET / "images" / split

    image_files = [
        p for p in images_dir.iterdir()
        if p.suffix.lower() in {".jpg", ".jpeg", ".png"}
    ]

    image_counts[split] = len(image_files)

    for label_file in labels_dir.glob("*.txt"):
        with open(label_file, "r", encoding="utf-8") as f:
            for line_number, line in enumerate(f, start=1):
                parts = line.strip().split()

                if not parts:
                    continue

                try:
                    if len(parts) != 5:
                        raise ValueError("Expected 5 values")

                    class_id = int(parts[0])
                    coords = [float(x) for x in parts[1:]]

                    if class_id not in names:
                        raise ValueError("Invalid class ID")

                    if not all(0 <= x <= 1 for x in coords):
                        raise ValueError("Coordinates out of range")

                    if coords[2] <= 0 or coords[3] <= 0:
                        raise ValueError("Invalid box size")

                    x, y, w, h = coords
                    if (
                        x - w / 2 < -1e-6
                        or x + w / 2 > 1 + 1e-6
                        or y - h / 2 < -1e-6
                        or y + h / 2 > 1 + 1e-6
                    ):
                        raise ValueError("Box outside image")

                    counts[split][class_id] += 1

                except (ValueError, IndexError) as exc:
                    invalid_labels.append(
                        f"{label_file.name}:{line_number} - {exc}"
                    )

output_dir = ROOT / "dataset_reports"
output_dir.mkdir(exist_ok=True)

csv_path = output_dir / "class_distribution_34.csv"

with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)

    writer.writerow([
        "Class ID",
        "Class Name",
        "Train Boxes",
        "Val Boxes",
        "Test Boxes",
        "Total Boxes"
    ])

    for class_id in sorted(names):
        train = counts["train"][class_id]
        val = counts["val"][class_id]
        test = counts["test"][class_id]

        writer.writerow([
            class_id,
            names[class_id],
            train,
            val,
            test,
            train + val + test
        ])

print("\n=== DATASET SUMMARY ===")

for split in splits:
    print(
        f"{split}: {image_counts[split]} images, "
        f"{sum(counts[split].values())} boxes"
    )

print(f"\nNumber of classes: {num_classes}")

print("\n=== CLASS DISTRIBUTION ===")
print(f"{'ID':<4} {'Class':<42} {'Train':>7} {'Val':>7} {'Test':>7}")

for class_id in sorted(names):
    print(
        f"{class_id:<4} "
        f"{names[class_id]:<42} "
        f"{counts['train'][class_id]:>7} "
        f"{counts['val'][class_id]:>7} "
        f"{counts['test'][class_id]:>7}"
    )

print("\n=== LOWEST TRAIN BOX COUNTS ===")

for class_id, count in sorted(
    counts["train"].items(),
    key=lambda item: item[1]
)[:10]:
    print(f"{names[class_id]}: {count}")

# Include classes with zero training boxes
zero_classes = [
    names[i] for i in names
    if counts["train"][i] == 0
]

if zero_classes:
    print("\nClasses with zero train boxes:")
    for name in zero_classes:
        print("-", name)

print(f"\nInvalid label lines: {len(invalid_labels)}")

for error in invalid_labels[:20]:
    print(error)

print(f"\nReport saved to: {csv_path}")
