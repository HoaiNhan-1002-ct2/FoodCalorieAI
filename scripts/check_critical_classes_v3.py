
import csv
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "dataset" / "foodcalorie_v3"
REPORTS = ROOT / "dataset_reports"

PLAN = REPORTS / "duplicate_cleanup_plan_revised_v3.csv"
OUTPUT = REPORTS / "critical_classes_impact_v3.csv"

SPLITS = ("train", "val", "test")

CRITICAL_CLASSES = {
    4: "fried rice",
    20: "beef stew",
    27: "steamed bun",
    28: "steamed pork belly with taro",
    29: "steamed chicken with lime leaves",
    31: "vietnamese baguette sandwich",
    49: "xoi_xeo",
}

IMAGE_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".webp"
}


def resolve_path(value):
    path = Path(value)
    if not path.is_absolute():
        path = ROOT / path
    return path.resolve()


with PLAN.open(
    "r", encoding="utf-8-sig", newline=""
) as f:
    plan = list(csv.DictReader(f))

quarantine = {
    resolve_path(row["image_path"])
    for row in plan
    if row["final_action"] == "QUARANTINE_CANDIDATE"
}

stats = defaultdict(
    lambda: {
        "images_before": 0,
        "images_after": 0,
        "boxes_before": 0,
        "boxes_after": 0,
    }
)

for split in SPLITS:
    image_dir = DATASET / "images" / split
    label_dir = DATASET / "labels" / split

    for image in image_dir.iterdir():
        if (
            not image.is_file()
            or image.suffix.lower() not in IMAGE_EXTENSIONS
        ):
            continue

        label = label_dir / f"{image.stem}.txt"

        if not label.exists():
            raise FileNotFoundError(label)

        class_counts = {}

        with label.open("r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split()

                if not parts:
                    continue

                class_id = int(parts[0])

                if class_id in CRITICAL_CLASSES:
                    class_counts[class_id] = (
                        class_counts.get(class_id, 0) + 1
                    )

        is_quarantined = image.resolve() in quarantine

        for class_id, count in class_counts.items():
            record = stats[(split, class_id)]

            record["images_before"] += 1
            record["boxes_before"] += count

            if not is_quarantined:
                record["images_after"] += 1
                record["boxes_after"] += count


records = []

for split in SPLITS:
    for class_id, name in CRITICAL_CLASSES.items():
        values = stats[(split, class_id)]

        records.append({
            "split": split,
            "class_id": class_id,
            "class_name": name,
            **values,
            "images_removed": (
                values["images_before"]
                - values["images_after"]
            ),
        })

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT.open(
    "w", encoding="utf-8-sig", newline=""
) as f:
    writer = csv.DictWriter(
        f,
        fieldnames=list(records[0].keys())
    )
    writer.writeheader()
    writer.writerows(records)

print("=== CRITICAL CLASS IMAGE ANALYSIS ===")

for split in SPLITS:
    print(f"\n{split.upper()}")

    for record in records:
        if record["split"] != split:
            continue

        print(
            f"Class {record['class_id']:02d} "
            f"({record['class_name']}): "
            f"images {record['images_before']} -> "
            f"{record['images_after']} | "
            f"boxes {record['boxes_before']} -> "
            f"{record['boxes_after']}"
        )

print("\nReport saved:", OUTPUT)
print("No dataset files were modified.")
