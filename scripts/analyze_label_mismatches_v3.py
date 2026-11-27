
import ast
import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

INPUT_CSV = (
    ROOT / "dataset_reports"
    / "near_duplicate_label_audit_v3.csv"
)

OUTPUT_CSV = (
    ROOT / "dataset_reports"
    / "label_mismatch_details_v3.csv"
)


def parse_signatures(value):
    signatures = []

    for part in value.split(" | "):
        part = part.strip()

        if not part:
            continue

        signatures.append(
            tuple(ast.literal_eval(part))
        )

    return signatures


def classify_mismatch(signatures):
    if len(signatures) < 2:
        return "INSUFFICIENT_DATA"

    class_sets = [
        set(signature)
        for signature in signatures
    ]

    if all(
        class_set == class_sets[0]
        for class_set in class_sets[1:]
    ):
        return "BOX_COUNT_ONLY"

    return "DIFFERENT_CLASSES"


def main():
    if not INPUT_CSV.exists():
        print(f"Missing report: {INPUT_CSV}")
        return

    with INPUT_CSV.open(
        encoding="utf-8-sig",
        newline=""
    ) as f:
        rows = list(csv.DictReader(f))

    results = []
    summary = Counter()

    for row in rows:
        if row["audit_status"] != "CLASS_MISMATCH":
            continue

        signatures = parse_signatures(
            row["class_signatures"]
        )

        mismatch_type = classify_mismatch(
            signatures
        )

        summary[mismatch_type] += 1

        results.append({
            "group_id": row["group_id"],
            "splits": row["splits"],
            "group_size": row["group_size"],
            "mismatch_type": mismatch_type,
            "class_signatures": row["class_signatures"],
            "box_counts": row["box_counts"],
            "images": row["images"],
        })

    with OUTPUT_CSV.open(
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "group_id",
                "splits",
                "group_size",
                "mismatch_type",
                "class_signatures",
                "box_counts",
                "images",
            ]
        )

        writer.writeheader()
        writer.writerows(results)

    print("\n===== LABEL MISMATCH DETAILS =====")
    print(f"Total mismatch groups: {len(results)}")

    for key in [
        "BOX_COUNT_ONLY",
        "DIFFERENT_CLASSES",
        "INSUFFICIENT_DATA",
    ]:
        print(f"{key}: {summary[key]}")

    print("\nGroups with different class IDs:")

    different = [
        row for row in results
        if row["mismatch_type"] == "DIFFERENT_CLASSES"
    ]

    for row in different[:20]:
        print(
            f"Group {row['group_id']} | "
            f"Splits: {row['splits']} | "
            f"Classes: {row['class_signatures']}"
        )

    print(f"\nReport saved: {OUTPUT_CSV}")
    print("No dataset files were modified.")


if __name__ == "__main__":
    main()
