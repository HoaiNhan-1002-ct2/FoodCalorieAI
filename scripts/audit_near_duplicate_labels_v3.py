
import csv
from collections import defaultdict, Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "dataset" / "foodcalorie_v3"
REPORT_DIR = ROOT / "dataset_reports"

INPUT_CSV = REPORT_DIR / "near_duplicate_groups_v3.csv"
OUTPUT_CSV = REPORT_DIR / "near_duplicate_label_audit_v3.csv"

VALID_SPLITS = {"train", "val", "test"}


def get_image_path(split, image_path):
    path = Path(image_path.replace("\\", "/"))

    if path.is_absolute():
        return path

    if path.parts and path.parts[0] == "dataset":
        return ROOT / path

    if path.parts and path.parts[0] == "images":
        return DATASET / path

    if path.parts and path.parts[0] in VALID_SPLITS:
        return DATASET / "images" / path

    return DATASET / "images" / split / path.name


def read_labels(image_path, split):
    label_path = DATASET / "labels" / split / (
        image_path.stem + ".txt"
    )

    if not label_path.exists():
        return [], "MISSING_LABEL"

    labels = []

    try:
        for line in label_path.read_text(
            encoding="utf-8"
        ).splitlines():
            parts = line.strip().split()

            if not parts:
                continue

            if len(parts) != 5:
                return [], "INVALID_LABEL"

            class_id = int(parts[0])
            coords = tuple(float(x) for x in parts[1:])

            labels.append((class_id, coords))

    except (ValueError, OSError):
        return [], "INVALID_LABEL"

    return labels, "OK"


def main():
    if not INPUT_CSV.exists():
        print(f"Khong tim thay: {INPUT_CSV}")
        return

    groups = defaultdict(list)

    with INPUT_CSV.open(
        "r", encoding="utf-8-sig", newline=""
    ) as f:
        reader = csv.DictReader(f)

        for row in reader:
            group_id = row["group_id"]
            split = row["split"]
            image_path = get_image_path(
                split, row["image_path"]
            )

            groups[group_id].append(
                (split, image_path)
            )

    results = []
    summary = Counter()

    for group_id, members in groups.items():
        class_signatures = []
        box_counts = []
        splits = set()
        statuses = []

        for split, image_path in members:
            splits.add(split)

            if not image_path.exists():
                statuses.append("MISSING_IMAGE")
                continue

            labels, status = read_labels(
                image_path, split
            )

            statuses.append(status)

            if status == "OK":
                class_ids = tuple(sorted(
                    class_id for class_id, _ in labels
                ))

                class_signatures.append(class_ids)
                box_counts.append(len(labels))

        if any(s != "OK" for s in statuses):
            audit_status = "FILE_OR_LABEL_ERROR"

        elif len(set(class_signatures)) > 1:
            audit_status = "CLASS_MISMATCH"

        elif len(set(box_counts)) > 1:
            audit_status = "BOX_COUNT_MISMATCH"

        else:
            audit_status = "CLASS_AND_COUNT_MATCH"

        summary[audit_status] += 1

        results.append({
            "group_id": group_id,
            "group_size": len(members),
            "splits": ",".join(sorted(splits)),
            "audit_status": audit_status,
            "class_signatures": " | ".join(
                str(x) for x in class_signatures
            ),
            "box_counts": " | ".join(
                str(x) for x in box_counts
            ),
            "images": " | ".join(
                str(path) for _, path in members
            ),
        })

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    with OUTPUT_CSV.open(
        "w", encoding="utf-8-sig", newline=""
    ) as f:
        writer = csv.DictWriter(
            f, fieldnames=[
                "group_id",
                "group_size",
                "splits",
                "audit_status",
                "class_signatures",
                "box_counts",
                "images",
            ]
        )

        writer.writeheader()
        writer.writerows(results)

    print("\n===== NEAR DUPLICATE LABEL AUDIT =====")
    print(f"Total groups: {len(groups)}")

    for status, count in sorted(summary.items()):
        print(f"{status}: {count}")

    print(f"\nReport saved: {OUTPUT_CSV}")
    print("No images or labels were modified.")


if __name__ == "__main__":
    main()
