
import csv
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "dataset" / "foodcalorie_v3"

PLAN = (
    ROOT
    / "dataset_reports"
    / "duplicate_cleanup_plan_revised_v3.csv"
)

with PLAN.open("r", encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

groups = defaultdict(list)
image_actions = defaultdict(set)

errors = []
missing_images = []
missing_labels = []

for row in rows:
    group_id = int(row["group_id"])
    action = row["final_action"]

    groups[group_id].append(row)
    image_actions[row["image_path"]].add(action)

    image = Path(row["image_path"])

    if not image.is_absolute():
        image = ROOT / image

    if not image.exists():
        missing_images.append(str(image))

    # Convert image path to corresponding YOLO label path
    parts = list(image.parts)

    try:
        images_index = parts.index("images")
        parts[images_index] = "labels"
        label = Path(*parts).with_suffix(".txt")
    except ValueError:
        errors.append(
            f"Group {group_id}: invalid image path {image}"
        )
        continue

    if not label.exists():
        missing_labels.append(str(label))

for group_id, entries in groups.items():
    actions = Counter(
        entry["final_action"] for entry in entries
    )

    if actions["MANUAL_REVIEW"]:
        if actions["MANUAL_REVIEW"] != len(entries):
            errors.append(
                f"Group {group_id}: mixed manual review actions"
            )
    else:
        if actions["KEEP"] != 1:
            errors.append(
                f"Group {group_id}: expected exactly one KEEP"
            )

        if actions["QUARANTINE_CANDIDATE"] != len(entries) - 1:
            errors.append(
                f"Group {group_id}: invalid quarantine count"
            )

for image, actions in image_actions.items():
    if len(actions) > 1:
        errors.append(
            f"Conflicting actions for image: {image}"
        )

image_counts = Counter(
    row["image_path"] for row in rows
)

duplicate_entries = [
    image for image, count in image_counts.items()
    if count > 1
]

print("=== CLEANUP PLAN VALIDATION ===")
print("Total records:", len(rows))
print("Total groups:", len(groups))
print("Duplicate image entries:", len(duplicate_entries))
print("Missing images:", len(missing_images))
print("Missing labels:", len(missing_labels))
print("Logic errors:", len(errors))

if duplicate_entries:
    print("\nDuplicate entries:")
    for item in duplicate_entries[:10]:
        print(" ", item)

if missing_images:
    print("\nMissing images:")
    for item in missing_images[:10]:
        print(" ", item)

if missing_labels:
    print("\nMissing labels:")
    for item in missing_labels[:10]:
        print(" ", item)

if errors:
    print("\nLogic errors:")
    for item in errors[:10]:
        print(" ", item)

if (
    not duplicate_entries
    and not missing_images
    and not missing_labels
    and not errors
):
    print("\nVALIDATION PASSED")
else:
    print("\nVALIDATION FAILED")

print("\nNo dataset files were modified.")
