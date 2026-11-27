
from pathlib import Path
from collections import Counter
import yaml

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "dataset_sources" / "viet_nam_foods_v3"

with open(DATASET / "data.yaml", encoding="utf-8") as f:
    config = yaml.safe_load(f)

names = config["names"]
if isinstance(names, dict):
    names = {int(k): v for k, v in names.items()}
else:
    names = dict(enumerate(names))

splits = {
    "train": "train",
    "val": "valid",
    "test": "test",
}

counts = {split: Counter() for split in splits}
errors = []

for split, folder in splits.items():
    labels_dir = DATASET / folder / "labels"

    for label_file in labels_dir.glob("*.txt"):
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

                if class_id not in names:
                    raise ValueError("Invalid class ID")

                if not all(0 <= v <= 1 for v in (x, y, w, h)):
                    raise ValueError("Coordinate out of range")

                if w <= 0 or h <= 0:
                    raise ValueError("Invalid box size")

                if (
                    x - w / 2 < -1e-6
                    or x + w / 2 > 1 + 1e-6
                    or y - h / 2 < -1e-6
                    or y + h / 2 > 1 + 1e-6
                ):
                    raise ValueError("Box outside image")

                counts[split][class_id] += 1

            except ValueError as exc:
                errors.append(
                    f"{label_file}:{line_number} - {exc}"
                )

print("\n=== ROBOfLOW DATASET DISTRIBUTION ===")
print(f"{'ID':<4} {'Class':<25} {'Train':>7} {'Val':>7} {'Test':>7}")

for class_id, name in sorted(names.items()):
    print(
        f"{class_id:<4} {name:<25} "
        f"{counts['train'][class_id]:>7} "
        f"{counts['val'][class_id]:>7} "
        f"{counts['test'][class_id]:>7}"
    )

print(f"\nInvalid label lines: {len(errors)}")
for error in errors[:20]:
    print(error)
