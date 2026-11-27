
import csv
from collections import defaultdict, Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "dataset_reports"
DATASET = ROOT / "dataset" / "foodcalorie_v3"

PLAN = REPORTS / "duplicate_cleanup_plan_revised_v3.csv"
OUTPUT = REPORTS / "rebalance_options_v3.csv"

TARGET_CLASSES = {
    4: "fried rice",
    20: "beef stew",
    24: "chinese sausage",
    27: "steamed bun",
    28: "steamed pork belly with taro",
    31: "vietnamese baguette sandwich",
}

with PLAN.open(
    "r", encoding="utf-8-sig", newline=""
) as f:
    rows = list(csv.DictReader(f))

groups = defaultdict(list)

for row in rows:
    groups[int(row["group_id"])].append(row)


def resolve_path(value):
    path = Path(value)
    if not path.is_absolute():
        path = ROOT / path
    return path.resolve()


def get_classes(image_path):
    image = resolve_path(image_path)
    parts = list(image.parts)

    try:
        index = parts.index("images")
    except ValueError:
        raise ValueError(f"Invalid image path: {image}")

    parts[index] = "labels"
    label = Path(*parts).with_suffix(".txt")

    if not label.exists():
        raise FileNotFoundError(label)

    classes = set()

    with label.open("r", encoding="utf-8") as f:
        for line in f:
            values = line.strip().split()
            if values:
                classes.add(int(values[0]))

    return classes


records = []

for group_id, entries in sorted(groups.items()):
    splits = {row["split"] for row in entries}

    # Only groups with Train and an evaluation split
    if "train" not in splits:
        continue

    if not ({"val", "test"} & splits):
        continue

    # Exclude unresolved manual-review groups
    if any(
        row["final_action"] == "MANUAL_REVIEW"
        for row in entries
    ):
        continue

    for row in entries:
        if row["split"] not in {"val", "test"}:
            continue

        classes = get_classes(row["image_path"])

        for class_id in classes & TARGET_CLASSES.keys():
            records.append({
                "group_id": group_id,
                "class_id": class_id,
                "class_name": TARGET_CLASSES[class_id],
                "candidate_split": row["split"],
                "image_path": row["image_path"],
            })


OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT.open(
    "w", encoding="utf-8-sig", newline=""
) as f:
    writer = csv.DictWriter(
        f,
        fieldnames=[
            "group_id",
            "class_id",
            "class_name",
            "candidate_split",
            "image_path",
        ],
    )
    writer.writeheader()
    writer.writerows(records)

summary = defaultdict(set)

for record in records:
    key = (
        record["class_id"],
        record["candidate_split"],
    )
    summary[key].add(record["group_id"])

print("=== REBALANCE OPPORTUNITY ANALYSIS ===")

for class_id, name in TARGET_CLASSES.items():
    print(f"\nClass {class_id:02d} ({name})")

    for split in ("val", "test"):
        count = len(summary[(class_id, split)])
        print(
            f"  Candidate groups for {split}: {count}"
        )

print("\nReport saved:", OUTPUT)
print("No dataset files were modified.")
