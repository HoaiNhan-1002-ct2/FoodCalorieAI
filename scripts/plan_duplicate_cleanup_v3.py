
from pathlib import Path
from collections import defaultdict, Counter
import csv

ROOT = Path(__file__).resolve().parents[1]

INPUT = (
    ROOT / "dataset_reports" /
    "near_duplicate_groups_v3.csv"
)

OUTPUT = (
    ROOT / "dataset_reports" /
    "duplicate_cleanup_plan_v3.csv"
)

PRIORITY = {
    "train": 0,
    "test": 1,
    "val": 2,
}

groups = defaultdict(list)

with INPUT.open(encoding="utf-8-sig", newline="") as f:
    for row in csv.DictReader(f):
        groups[int(row["group_id"])].append(row)

summary = Counter()

with OUTPUT.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.writer(f)

    writer.writerow([
        "group_id",
        "group_size",
        "split",
        "image_path",
        "action",
        "reason",
    ])

    for group_id, entries in sorted(groups.items()):
        entries = sorted(
            entries,
            key=lambda item: (
                PRIORITY[item["split"]],
                item["image_path"]
            )
        )

        keeper = entries[0]

        for entry in entries:
            is_keeper = (
                entry["image_path"] ==
                keeper["image_path"]
            )

            action = (
                "KEEP_CANDIDATE"
                if is_keeper
                else "REVIEW_QUARANTINE"
            )

            reason = (
                "Preferred representative of candidate group"
                if is_keeper
                else "Possible duplicate; requires visual review"
            )

            writer.writerow([
                group_id,
                entry["group_size"],
                entry["split"],
                entry["image_path"],
                action,
                reason,
            ])

            summary[action] += 1

print("=== DUPLICATE CLEANUP PLAN ===")
print("Candidate groups:", len(groups))
print("KEEP_CANDIDATE:", summary["KEEP_CANDIDATE"])
print("REVIEW_QUARANTINE:", summary["REVIEW_QUARANTINE"])

print("\nReport saved to:", OUTPUT)
print("No images or labels were modified.")
