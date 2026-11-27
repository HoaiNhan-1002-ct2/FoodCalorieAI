from pathlib import Path
import csv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPORT_FILE = PROJECT_ROOT / "reports" / "uecfood256_class_stats.csv"


def main():
    if not REPORT_FILE.exists():
        print(f"[ERROR] Không tìm thấy:")
        print(REPORT_FILE)
        return

    rows = []

    with REPORT_FILE.open("r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)

        for row in reader:
            rows.append({
                "class_id": int(row["class_id"]),
                "class_name": row["class_name"],
                "images": int(row["images"]),
                "annotations": int(row["annotations"]),
            })

    # Sắp xếp theo số lượng ảnh giảm dần
    rows.sort(key=lambda x: x["images"], reverse=True)

    print()
    print("=" * 90)
    print("UECFOOD-256 - CLASS ANALYSIS")
    print("=" * 90)

    print()
    print(f"Total classes: {len(rows)}")

    print()
    print("-" * 90)
    print(f"{'Rank':<6}{'ID':<8}{'Class name':<35}{'Images':>12}{'Boxes':>12}")
    print("-" * 90)

    for rank, row in enumerate(rows, start=1):
        print(
            f"{rank:<6}"
            f"{row['class_id']:<8}"
            f"{row['class_name'][:34]:<35}"
            f"{row['images']:>12}"
            f"{row['annotations']:>12}"
        )

    print("-" * 90)

    # Top 30
    top30 = rows[:30]

    print()
    print("=" * 90)
    print("TOP 30 CLASSES BY NUMBER OF IMAGES")
    print("=" * 90)

    print()
    print(f"{'Rank':<6}{'ID':<8}{'Class name':<35}{'Images':>12}{'Boxes':>12}")
    print("-" * 90)

    for rank, row in enumerate(top30, start=1):
        print(
            f"{rank:<6}"
            f"{row['class_id']:<8}"
            f"{row['class_name'][:34]:<35}"
            f"{row['images']:>12}"
            f"{row['annotations']:>12}"
        )

    print()
    print("=" * 90)
    print("TOP 20 CLASSES - DATA FOR CLASS SELECTION")
    print("=" * 90)

    for rank, row in enumerate(rows[:20], start=1):
        print(
            f"{rank:2d}. "
            f"ID={row['class_id']:3d} | "
            f"{row['class_name']} | "
            f"images={row['images']} | "
            f"boxes={row['annotations']}"
        )

    print()
    print("=" * 90)
    print("ANALYSIS COMPLETED")
    print("=" * 90)


if __name__ == "__main__":
    main()