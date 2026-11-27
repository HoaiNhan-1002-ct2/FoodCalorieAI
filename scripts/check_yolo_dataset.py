from pathlib import Path
from collections import Counter
from PIL import Image
import csv


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_ROOT = (
    PROJECT_ROOT
    / "dataset"
    / "uecfood256_yolo"
)

REPORT_ROOT = PROJECT_ROOT / "reports"

SPLITS = ["train", "val", "test"]

NUM_CLASSES = 20
EPS = 1e-6

def print_header(title):
    print()
    print("=" * 80)
    print(title)
    print("=" * 80)


def check_data_yaml():

    print_header("1. DATA.YAML CHECK")

    yaml_file = DATASET_ROOT / "data.yaml"

    if not yaml_file.exists():
        print("[ERROR] data.yaml không tồn tại")
        return False

    content = yaml_file.read_text(
        encoding="utf-8"
    )

    print(f"Found: {yaml_file}")

    if "nc: 20" not in content:
        print("[WARNING] nc không phải 20")

    print()
    print(content)

    return True


def check_split(split):

    image_dir = DATASET_ROOT / "images" / split
    label_dir = DATASET_ROOT / "labels" / split

    images = list(image_dir.glob("*"))
    labels = list(label_dir.glob("*.txt"))

    image_files = {
        p.stem
        for p in images
        if p.suffix.lower() in [
            ".jpg",
            ".jpeg",
            ".png",
        ]
    }

    label_files = {
        p.stem
        for p in labels
    }

    missing_labels = image_files - label_files
    orphan_labels = label_files - image_files

    print()
    print(f"[{split.upper()}]")
    print(f"Images        : {len(image_files)}")
    print(f"Labels        : {len(label_files)}")
    print(f"Missing labels: {len(missing_labels)}")
    print(f"Orphan labels : {len(orphan_labels)}")

    invalid_labels = []
    total_boxes = 0
    class_counter = Counter()

    for label_file in labels:

        with label_file.open(
            "r",
            encoding="utf-8"
        ) as f:

            for line_number, line in enumerate(
                f,
                start=1
            ):

                line = line.strip()

                if not line:
                    continue

                parts = line.split()

                if len(parts) != 5:

                    invalid_labels.append({
                        "file": label_file.name,
                        "line": line_number,
                        "reason": "Expected 5 values",
                        "content": line,
                    })

                    continue

                try:

                    class_id = int(parts[0])

                    x = float(parts[1])
                    y = float(parts[2])
                    w = float(parts[3])
                    h = float(parts[4])

                except ValueError:

                    invalid_labels.append({
                        "file": label_file.name,
                        "line": line_number,
                        "reason": "Non-numeric value",
                        "content": line,
                    })

                    continue

                # Class ID
                if not 0 <= class_id < NUM_CLASSES:

                    invalid_labels.append({
                        "file": label_file.name,
                        "line": line_number,
                        "reason": "Invalid class ID",
                        "content": line,
                    })

                    continue

                # YOLO normalized coordinates
                valid_values = (
                    0 <= x <= 1
                    and
                    0 <= y <= 1
                    and
                    0 < w <= 1
                    and
                    0 < h <= 1
                )

                if not valid_values:

                    invalid_labels.append({
                        "file": label_file.name,
                        "line": line_number,
                        "reason": "Invalid normalized bbox",
                        "content": line,
                    })

                    continue

                # Bounding box must stay inside image
                if (
                    x - w / 2 < -EPS
                    or
                    x + w / 2 > 1 + EPS
                    or
                    y - h / 2 < -EPS
                    or
                    y + h / 2 > 1 + EPS
                ):

                    invalid_labels.append({
                        "file": label_file.name,
                        "line": line_number,
                        "reason": "BBox outside image",
                        "content": line,
                    })

                    continue

                total_boxes += 1
                class_counter[class_id] += 1

    print(f"Valid boxes   : {total_boxes}")
    print(f"Invalid labels: {len(invalid_labels)}")

    return {
        "split": split,
        "images": len(image_files),
        "labels": len(label_files),
        "missing_labels": len(missing_labels),
        "orphan_labels": len(orphan_labels),
        "boxes": total_boxes,
        "invalid_labels": invalid_labels,
        "class_counter": class_counter,
    }


def check_images(split):

    print()
    print(f"[IMAGE CHECK] {split.upper()}")

    image_dir = DATASET_ROOT / "images" / split

    broken = []

    for image_file in image_dir.iterdir():

        if image_file.suffix.lower() not in [
            ".jpg",
            ".jpeg",
            ".png",
        ]:
            continue

        try:

            with Image.open(image_file) as img:
                img.verify()

        except Exception as e:

            broken.append({
                "file": image_file.name,
                "error": str(e),
            })

    print(f"Broken images: {len(broken)}")

    return broken


def save_reports(results):

    REPORT_ROOT.mkdir(
        parents=True,
        exist_ok=True
    )

    # --------------------------------------------------
    # Dataset summary
    # --------------------------------------------------

    summary_file = (
        REPORT_ROOT
        / "yolo_dataset_check.csv"
    )

    with summary_file.open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as f:

        writer = csv.writer(f)

        writer.writerow([
            "split",
            "images",
            "labels",
            "missing_labels",
            "orphan_labels",
            "boxes",
            "invalid_labels",
        ])

        for result in results:

            writer.writerow([
                result["split"],
                result["images"],
                result["labels"],
                result["missing_labels"],
                result["orphan_labels"],
                result["boxes"],
                len(result["invalid_labels"]),
            ])

    # --------------------------------------------------
    # Invalid labels
    # --------------------------------------------------

    invalid_file = (
        REPORT_ROOT
        / "yolo_invalid_labels.csv"
    )

    with invalid_file.open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as f:

        writer = csv.writer(f)

        writer.writerow([
            "split",
            "file",
            "line",
            "reason",
            "content",
        ])

        for result in results:

            for item in result["invalid_labels"]:

                writer.writerow([
                    result["split"],
                    item["file"],
                    item["line"],
                    item["reason"],
                    item["content"],
                ])

    # --------------------------------------------------
    # Class distribution
    # --------------------------------------------------

    class_file = (
        REPORT_ROOT
        / "yolo_class_distribution.csv"
    )

    with class_file.open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as f:

        writer = csv.writer(f)

        writer.writerow([
            "class_id",
            "train",
            "val",
            "test",
            "total",
        ])

        for class_id in range(NUM_CLASSES):

            values = []

            total = 0

            for result in results:

                value = result[
                    "class_counter"
                ].get(class_id, 0)

                values.append(value)

                total += value

            writer.writerow([
                class_id,
                values[0],
                values[1],
                values[2],
                total,
            ])

    print()
    print("Reports saved:")
    print(summary_file)
    print(invalid_file)
    print(class_file)


def main():

    print_header(
        "FoodCalorieAI - YOLO DATASET CHECK"
    )

    print(f"Dataset: {DATASET_ROOT}")

    if not DATASET_ROOT.exists():

        print(
            "[ERROR] YOLO dataset không tồn tại."
        )

        return

    check_data_yaml()

    results = []

    all_broken_images = []

    for split in SPLITS:

        result = check_split(split)

        results.append(result)

        broken = check_images(split)

        all_broken_images.extend(
            [
                {
                    "split": split,
                    **item,
                }
                for item in broken
            ]
        )

    save_reports(results)

    print_header("FINAL SUMMARY")

    total_images = sum(
        r["images"]
        for r in results
    )

    total_boxes = sum(
        r["boxes"]
        for r in results
    )

    total_invalid = sum(
        len(r["invalid_labels"])
        for r in results
    )

    print(f"Total images : {total_images}")
    print(f"Total boxes  : {total_boxes}")
    print(f"Invalid labels: {total_invalid}")
    print(
        f"Broken images: "
        f"{len(all_broken_images)}"
    )

    print()

    if (
        total_invalid == 0
        and
        len(all_broken_images) == 0
    ):

        print(
            "RESULT: YOLO DATASET FORMAT OK"
        )

    else:

        print(
            "RESULT: CẦN XỬ LÝ LỖI"
        )

    print()
    print("=" * 80)


if __name__ == "__main__":
    main()