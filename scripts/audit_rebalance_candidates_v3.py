
import csv
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "dataset_reports"

OPTIONS = REPORTS / "rebalance_options_v3.csv"
AUDIT = REPORTS / "near_duplicate_label_audit_v3.csv"
OUTPUT = REPORTS / "rebalance_candidate_audit_v3.csv"

with OPTIONS.open(
    "r", encoding="utf-8-sig", newline=""
) as f:
    options = list(csv.DictReader(f))

with AUDIT.open(
    "r", encoding="utf-8-sig", newline=""
) as f:
    audit_rows = list(csv.DictReader(f))

audit_map = {
    int(row["group_id"]): row["audit_status"]
    for row in audit_rows
}

groups = defaultdict(list)

for row in options:
    groups[int(row["group_id"])].append(row)

results = []
summary = Counter()

for group_id, entries in sorted(groups.items()):
    status = audit_map.get(group_id, "UNKNOWN")

    if status == "CLASS_AND_COUNT_MATCH":
        category = "MATCH"
    elif status == "CLASS_MISMATCH":
        category = "NEEDS_LABEL_REVIEW"
    else:
        category = "UNKNOWN"

    splits = sorted({
        row["candidate_split"]
        for row in entries
    })

    classes = sorted({
        int(row["class_id"])
        for row in entries
    })

    results.append({
        "group_id": group_id,
        "candidate_splits": ",".join(splits),
        "target_classes": ",".join(map(str, classes)),
        "audit_status": status,
        "review_category": category,
    })

    summary[category] += 1

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT.open(
    "w", encoding="utf-8-sig", newline=""
) as f:
    writer = csv.DictWriter(
        f,
        fieldnames=[
            "group_id",
            "candidate_splits",
            "target_classes",
            "audit_status",
            "review_category",
        ],
    )
    writer.writeheader()
    writer.writerows(results)

print("=== REBALANCE CANDIDATE AUDIT ===")
print("Unique candidate groups:", len(groups))
print("MATCH:", summary["MATCH"])
print(
    "NEEDS_LABEL_REVIEW:",
    summary["NEEDS_LABEL_REVIEW"]
)
print("UNKNOWN:", summary["UNKNOWN"])

print("\nReport saved:", OUTPUT)
print("No dataset files were modified.")
