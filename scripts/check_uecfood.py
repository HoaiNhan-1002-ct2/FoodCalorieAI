from pathlib import Path
from collections import defaultdict
from PIL import Image
import csv
import sys


# ============================================================
# CONFIG
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATASET_ROOT = PROJECT_ROOT / "dataset" / "uecfood256_raw"
REPORT_ROOT = PROJECT_ROOT / "reports"

EXPECTED_CLASSES = 256


# ============================================================
# HELPERS
# ============================================================

def print_header(title):
    print()
    print("=" * 70)
    print(title)
    print("=" * 70)


def parse_category_file():
    """
    Read category.txt.

    Expected general format:
        food_id food_name

    Example:
        1 rice
        2 eels_on_rice
    """

    category_file = DATASET_ROOT / "category.txt"

    categories = {}

    if not category_file.exists():
        print(f"[WARNING] Missing: {category_file}")
        return categories

    with category_file.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()

            if not line:
                continue

            parts = line.split(maxsplit=1)

            if len(parts) < 2:
                continue

            try:
                class_id = int(parts[0])
            except ValueError:
                continue

            class_name = parts[1].strip()

            categories[class_id] = class_name

    return categories


def parse_bb_info(bb_file):
    """
    Read UECFOOD bb_info.txt.

    Expected format:
        image_id x1 y1 x2 y2

    The first line is normally a header.
    """

    annotations = []

    if not bb_file.exists():
        return annotations

    with bb_file.open("r", encoding="utf-8", errors="ignore") as f:

        for line_number, line in enumerate(f, start=1):

            line = line.strip()

            if not line:
                continue

            parts = line.split()

            # Skip header / malformed line
            if len(parts) < 5:
                continue

            try:
                image_id = parts[0]
                x1 = int(parts[1])
                y1 = int(parts[2])
                x2 = int(parts[3])
                y2 = int(parts[4])
            except ValueError:
                # Usually header line
                continue

            annotations.append(
                {
                    "image_id": image_id,
                    "x1": x1,
                    "y1": y1,
                    "x2": x2,
                    "y2": y2,
                }
            )

    return annotations


def find_image(class_dir, image_id):
    """
    Find image by image ID.

    Normally images are .jpg.
    """

    candidates = [
        class_dir / f"{image_id}.jpg",
        class_dir / f"{image_id}.jpeg",
        class_dir / f"{image_id}.JPG",
        class_dir / f"{image_id}.JPEG",
    ]

    for path in candidates:
        if path.exists():
            return path

    return None


# ============================================================
# MAIN CHECK
# ============================================================

def main():

    print_header("FoodCalorieAI - UECFOOD-256 DATASET CHECK")

    print(f"Project root : {PROJECT_ROOT}")
    print(f"Dataset root : {DATASET_ROOT}")

    if not DATASET_ROOT.exists():
        print()
        print("[ERROR] Dataset directory does not exist.")
        print()
        print("Expected:")
        print(DATASET_ROOT)
        print()
        print("Please put UECFOOD-256 into:")
        print("dataset/uecfood256_raw/")
        sys.exit(1)

    REPORT_ROOT.mkdir(parents=True, exist_ok=True)

    # --------------------------------------------------------
    # Categories
    # --------------------------------------------------------

    print_header("1. CATEGORY CHECK")

    categories = parse_category_file()

    print(f"Categories found in category.txt: {len(categories)}")

    if categories:
        for class_id in sorted(categories)[:10]:
            print(f"  {class_id:3d} -> {categories[class_id]}")

        if len(categories) > 10:
            print("  ...")

    # --------------------------------------------------------
    # Class folders
    # --------------------------------------------------------

    print_header("2. CLASS DIRECTORY CHECK")

    class_dirs = []

    for class_id in range(1, EXPECTED_CLASSES + 1):

        class_dir = DATASET_ROOT / str(class_id)

        if class_dir.exists() and class_dir.is_dir():
            class_dirs.append(class_dir)

    print(f"Class directories found: {len(class_dirs)} / {EXPECTED_CLASSES}")

    missing_classes = [
        class_id
        for class_id in range(1, EXPECTED_CLASSES + 1)
        if not (DATASET_ROOT / str(class_id)).exists()
    ]

    if missing_classes:
        print()
        print("[WARNING] Missing class folders:")
        print(missing_classes)

    # --------------------------------------------------------
    # Scan annotations
    # --------------------------------------------------------

    print_header("3. IMAGE + ANNOTATION SCAN")

    class_stats = []

    total_images_referenced = 0
    total_annotations = 0

    unique_images_global = set()

    invalid_boxes = []
    missing_images = []
    broken_images = []

    # Important:
    # The same image can appear in multiple class folders.
    # We therefore track image IDs globally.

    image_to_classes = defaultdict(set)
    image_to_annotations = defaultdict(list)

    for class_dir in class_dirs:

        class_id = int(class_dir.name)
        class_name = categories.get(class_id, f"class_{class_id}")

        bb_file = class_dir / "bb_info.txt"

        annotations = parse_bb_info(bb_file)

        image_ids = set()

        for ann in annotations:

            image_id = ann["image_id"]

            image_ids.add(image_id)
            total_annotations += 1

            global_key = image_id

            image_to_classes[global_key].add(class_id)

            image_to_annotations[global_key].append(
                {
                    "class_id": class_id,
                    **ann
                }
            )

            image_path = find_image(class_dir, image_id)

            if image_path is None:

                missing_images.append(
                    {
                        "class_id": class_id,
                        "image_id": image_id,
                    }
                )

                continue

            unique_images_global.add(
                image_path.name
            )

            try:
                with Image.open(image_path) as img:

                    width, height = img.size

                    if width <= 0 or height <= 0:
                        raise ValueError("Invalid image size")

                    x1 = ann["x1"]
                    y1 = ann["y1"]
                    x2 = ann["x2"]
                    y2 = ann["y2"]

                    valid = (
                        0 <= x1 < x2 <= width
                        and
                        0 <= y1 < y2 <= height
                    )

                    if not valid:

                        invalid_boxes.append(
                            {
                                "class_id": class_id,
                                "image_id": image_id,
                                "width": width,
                                "height": height,
                                "x1": x1,
                                "y1": y1,
                                "x2": x2,
                                "y2": y2,
                            }
                        )

            except Exception as e:

                broken_images.append(
                    {
                        "class_id": class_id,
                        "image_id": image_id,
                        "error": str(e),
                    }
                )

        total_images_referenced += len(image_ids)

        class_stats.append(
            {
                "class_id": class_id,
                "class_name": class_name,
                "images": len(image_ids),
                "annotations": len(annotations),
            }
        )

    # --------------------------------------------------------
    # Print class statistics
    # --------------------------------------------------------

    print()
    print(
        f"Image references across class folders: "
        f"{total_images_referenced}"
    )

    print(
        f"Unique image filenames encountered: "
        f"{len(unique_images_global)}"
    )

    print(
        f"Total bounding-box annotations: "
        f"{total_annotations}"
    )

    print(
        f"Missing image references: "
        f"{len(missing_images)}"
    )

    print(
        f"Invalid bounding boxes: "
        f"{len(invalid_boxes)}"
    )

    print(
        f"Broken/unreadable images: "
        f"{len(broken_images)}"
    )

    # --------------------------------------------------------
    # Multi-food statistics
    # --------------------------------------------------------

    print_header("4. MULTI-FOOD IMAGE CHECK")

    multi_food_images = {
        image_id: classes
        for image_id, classes in image_to_classes.items()
        if len(classes) > 1
    }

    print(
        f"Images appearing with multiple classes: "
        f"{len(multi_food_images)}"
    )

    if multi_food_images:

        print()
        print("Examples:")

        for image_id, classes in list(multi_food_images.items())[:20]:

            class_names = [
                categories.get(
                    class_id,
                    f"class_{class_id}"
                )
                for class_id in sorted(classes)
            ]

            print(
                f"  {image_id}: "
                f"{', '.join(class_names)}"
            )

    # --------------------------------------------------------
    # Save class statistics
    # --------------------------------------------------------

    stats_file = REPORT_ROOT / "uecfood256_class_stats.csv"

    with stats_file.open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=[
                "class_id",
                "class_name",
                "images",
                "annotations",
            ],
        )

        writer.writeheader()
        writer.writerows(class_stats)

    # --------------------------------------------------------
    # Save invalid boxes
    # --------------------------------------------------------

    invalid_file = REPORT_ROOT / "uecfood256_invalid_boxes.csv"

    with invalid_file.open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=[
                "class_id",
                "image_id",
                "width",
                "height",
                "x1",
                "y1",
                "x2",
                "y2",
            ],
        )

        writer.writeheader()
        writer.writerows(invalid_boxes)

    # --------------------------------------------------------
    # Save missing images
    # --------------------------------------------------------

    missing_file = REPORT_ROOT / "uecfood256_missing_images.csv"

    with missing_file.open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=[
                "class_id",
                "image_id",
            ],
        )

        writer.writeheader()
        writer.writerows(missing_images)

    # --------------------------------------------------------
    # Save broken images
    # --------------------------------------------------------

    broken_file = REPORT_ROOT / "uecfood256_broken_images.csv"

    with broken_file.open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=[
                "class_id",
                "image_id",
                "error",
            ],
        )

        writer.writeheader()
        writer.writerows(broken_images)

    # --------------------------------------------------------
    # Final
    # --------------------------------------------------------

    print_header("5. REPORTS")

    print(f"Saved:")
    print(f"  {stats_file}")
    print(f"  {invalid_file}")
    print(f"  {missing_file}")
    print(f"  {broken_file}")

    print()
    print("=" * 70)
    print("DATASET CHECK COMPLETED")
    print("=" * 70)


if __name__ == "__main__":
    main()