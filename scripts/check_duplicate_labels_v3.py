
from pathlib import Path
from collections import defaultdict, Counter
import csv

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "dataset_reports" / "near_duplicate_groups_v3.csv"
OUTPUT = ROOT / "dataset_reports" / "duplicate_label_review_v3.csv"

groups = defaultdict(list)

with INPUT.open(encoding="utf-8-sig", newline="") as f:
    for row in csv.DictReader(f):
        groups[int(row["group_id"])].append(row)

def get_label_info(image_path):
    image_path = Path(image_path)

    # Expected V3 layout:
    # images/<split>/<image_name>
    # labels/<split>/<image_name>.txt
    label_path = (
        image_path.parents[2]
        / "labels"
        / image_path.parent.name
        / (image_path.stem + ".txt")
    )

    if not label_path.exists():
        return None, None, str(label_path)

    class_ids = []
    lines = []

    for line in label_path.read_text(
        encoding="utf-8"
    ).splitlines():
        parts = line.strip().split()

        if not parts:
            continue

        class_ids.append(int(parts[0]))
        lines.append(line.strip())

    return sorted(set(class_ids)), len(lines), str(label_path)

summary = Counter()

with OUTPUT.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.writer(f)

    writer.writerow([
        "group_id",
        "split",
        "image_path",
        "label_path",
        "class_ids",
        "box_count",
        "group_status",
    ])

    for group_id, entries in sorted(groups.items()):
        inspected = []

        for entry in entries:
            classes, box_count, label_path = get_label_info(
                entry["image_path"]
            )

            inspected.append({
                **entry,
                "classes": classes,
                "box_count": box_count,
                "label_path": label_path,
            })

        signatures = {
            tuple(item["classes"])
            for item in inspected
            if item["classes"] is not None
        }

        missing = any(
            item["classes"] is None for item in inspected
        )

        if missing:
            status = "MISSING_LABEL"
        elif len(signatures) > 1:
            status = "CLASS_MISMATCH"
        else:
            status = "SAME_CLASSES"

        summary[status] += 1

        for item in inspected:
            writer.writerow([
                group_id,
                item["split"],
                item["image_path"],
                item["label_path"],
                item["classes"],
                item["box_count"],
                status,
            ])

print("=== DUPLICATE LABEL REVIEW ===")
print("Total groups:", len(groups))
print("Same class sets:", summary["SAME_CLASSES"])
print("Class mismatches:", summary["CLASS_MISMATCH"])
print("Missing labels:", summary["MISSING_LABEL"])

print("\nReport saved to:", OUTPUT)
print("No files were modified.")
