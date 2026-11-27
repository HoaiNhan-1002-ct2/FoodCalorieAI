
import csv
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "dataset" / "foodcalorie_v3"
REPORTS = ROOT / "dataset_reports"

PLAN = REPORTS / "duplicate_cleanup_plan_revised_v3.csv"
OUTPUT = REPORTS / "all_class_coverage_v3.csv"

SPLITS = ("train", "val", "test")
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

with (DATASET / "data.yaml").open(
    "r", encoding="utf-8"
) as f:
    config = yaml.safe_load(f)

raw_names = config["names"]

if isinstance(raw_names, dict):
    names = {
        int(k): v for k, v in raw_names.items()
    }
else:
    names = dict(enumerate(raw_names))

with PLAN.open(
    "r", encoding="utf-8-sig", newline=""
) as f:
    plan = list(csv.DictReader(f))


def absolute_path(value):
    path = Path(value)

    if not path.is_absolute():
        path = ROOT / path

    return path.resolve()


quarantine = {
    absolute_path(row["image_path"])
    for row in plan
    if row["final_action"] == "QUARANTINE_CANDIDATE"
}

coverage = defaultdict(
    lambda: {
        "before": 0,
        "after": 0,
    }
)

for split in SPLITS:
    image_dir = DATASET / "images" / split
    label_dir = DATASET / "labels" / split

    for image in image_dir.iterdir():
        if (
            not image.is_file()
            or image.suffix.lower() not in EXTENSIONS
        ):
            continue

        label = label_dir / f"{image.stem}.txt"

        if not label.exists():
            raise FileNotFoundError(label)

        class_ids = set()

        with label.open(
            "r", encoding="utf-8"
        ) as f:
            for line in f:
                parts = line.strip().split()

                if parts:
                    class_ids.add(int(parts[0]))

        for class_id in class_ids:
            if class_id not in names:
                raise ValueError(
                    f"Unknown class {class_id}: {label}"
                )

            record = coverage[(split, class_id)]
            record["before"] += 1

            if image.resolve() not in quarantine:
                record["after"] += 1


records = []

for class_id, name in sorted(names.items()):
    record = {
        "class_id": class_id,
        "class_name": name,
    }

    for split in SPLITS:
        values = coverage[(split, class_id)]

        record[f"{split}_before"] = values["before"]
        record[f"{split}_after"] = values["after"]

    records.append(record)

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


print("=== ALL CLASS COVERAGE ANALYSIS ===")
print("Total classes:", len(names))

for split in SPLITS:
    zero = []
    low = []

    for record in records:
        count = record[f"{split}_after"]

        if count == 0:
            zero.append(record)
        elif count < 20:
            low.append(record)

    print(f"\n{split.upper()}")
    print("Classes with 0 images:", len(zero))
    print("Classes with 1-19 images:", len(low))

    for record in zero + low:
        print(
            f"  Class {record['class_id']:02d} "
            f"({record['class_name']}): "
            f"{record[f'{split}_after']} images"
        )

print("\nReport saved:", OUTPUT)
print("No dataset files were modified.")
