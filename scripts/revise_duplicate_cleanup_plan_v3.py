
import csv
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "dataset_reports"

INPUT = REPORTS / "duplicate_cleanup_plan_v3.csv"
DECISIONS = REPORTS / "mismatch_decisions_v3.csv"
OUTPUT = REPORTS / "duplicate_cleanup_plan_revised_v3.csv"

with INPUT.open(encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

with DECISIONS.open(encoding="utf-8-sig", newline="") as f:
    decisions = {
        int(row["group_id"]): row
        for row in csv.DictReader(f)
    }

groups = defaultdict(list)

for row in rows:
    groups[int(row["group_id"])].append(row)

results = []

for group_id, entries in sorted(groups.items()):
    decision = decisions.get(group_id)

    # Groups requiring manual review are not approved
    if decision and decision["decision_status"] == "REVIEW":
        for entry in entries:
            results.append({
                **entry,
                "final_action": "MANUAL_REVIEW",
                "reason": decision["reason"],
            })
        continue

    preferred_split = None

    if decision and decision["decision_status"] == "PROPOSED":
        preferred_split = decision["preferred_split"]

    if preferred_split:
        candidates = [
            entry for entry in entries
            if entry["split"] == preferred_split
        ]

        if len(candidates) != 1:
            raise ValueError(
                f"Group {group_id}: expected one "
                f"preferred image in {preferred_split}"
            )

        keeper = candidates[0]
    else:
        candidates = [
            entry for entry in entries
            if entry["action"] == "KEEP_CANDIDATE"
        ]

        if len(candidates) != 1:
            raise ValueError(
                f"Group {group_id}: invalid keeper count"
            )

        keeper = candidates[0]

    for entry in entries:
        action = (
            "KEEP"
            if entry["image_path"] == keeper["image_path"]
            else "QUARANTINE_CANDIDATE"
        )

        results.append({
            **entry,
            "final_action": action,
            "reason": (
                "Preferred label decision"
                if preferred_split
                else "Original cleanup plan"
            ),
        })

fieldnames = list(rows[0].keys()) + [
    "final_action",
    "reason",
]

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(results)

summary = Counter(
    row["final_action"] for row in results
)

print("=== REVISED DUPLICATE CLEANUP PLAN ===")
print("Total groups:", len(groups))

for action in [
    "KEEP",
    "QUARANTINE_CANDIDATE",
    "MANUAL_REVIEW",
]:
    print(f"{action}: {summary[action]}")

print("\nReport saved:", OUTPUT)
print("No images or labels were modified.")


if __name__ == "__main__":
    pass
