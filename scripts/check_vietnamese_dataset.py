from pathlib import Path
from collections import Counter
import yaml

ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "dataset" / "vietnamese_food_15"

with open(DATASET / "data.yaml", encoding="utf-8") as f:
    config = yaml.safe_load(f)

names = config["names"]

for split in ["train", "valid", "test"]:
    label_dir = DATASET / split / "labels"
    counts = Counter()

    if not label_dir.exists():
        print(f"Missing: {label_dir}")
        continue

    for file in label_dir.glob("*.txt"):
        for line in file.read_text(encoding="utf-8").splitlines():
            parts = line.split()
            if parts:
                counts[int(parts[0])] += 1

    print(f"\n===== {split.upper()} =====")
    for i, name in enumerate(names):
        print(f"{i:2d} | {name:45s} | {counts[i]:5d} objects")