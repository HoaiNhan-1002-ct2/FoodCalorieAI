from pathlib import Path
from collections import defaultdict, Counter
import json
import random
import shutil
import csv

# ============================================================
# CONFIG
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_DATASET = PROJECT_ROOT / "dataset" / "uecfood256_raw"
OUTPUT_DATASET = PROJECT_ROOT / "dataset" / "uecfood256_yolo"
CONFIG_FILE = PROJECT_ROOT / "config" / "classes.json"
REPORT_DIR = PROJECT_ROOT / "reports"

# Dataset split
TRAIN_RATIO = 0.70
VAL_RATIO = 0.15
TEST_RATIO = 0.15

RANDOM_SEED = 42

# Selected UEC classes
SELECTED_CLASSES = {
    1: 0,    # rice
    5: 1,    # pork cutlet on rice
    6: 2,    # beef curry
    7: 3,    # sushi
    9: 4,    # fried rice
    12: 5,   # toast
    17: 6,   # hamburger
    18: 7,   # pizza
    19: 8,   # sandwiches
    20: 9,   # udon noodle
    22: 10,  # soba noodle
    23: 11,  # ramen noodle
    27: 12,  # spaghetti
    42: 13,  # jiaozi
    55: 14,  # fried chicken
    61: 15,  # steak
    68: 16,  # egg sunny-side up
    87: 17,  # green salad
    92: 18,  # beef bowl
    98: 19,  # french fries
}


# ============================================================
# UTILITY
# ============================================================

def print_header(title):
    print()
    print("=" * 80)
    print(title)
    print("=" * 80)


def parse_category_file():
    category_file = RAW_DATASET / "category.txt"

    categories = {}

    if not category_file.exists():
        raise FileNotFoundError(
            f"Không tìm thấy category.txt:\n{category_file}"
        )

    with category_file.open(
        "r",
        encoding="utf-8",
        errors="ignore"
    ) as f:

        for line in f:
            line = line.strip()

            if not line:
                continue

            parts = line.split(maxsplit=1)

            if len(parts) != 2:
                continue

            try:
                class_id = int(parts[0])
            except ValueError:
                continue

            categories[class_id] = parts[1].strip()

    return categories


def find_image(class_dir, image_id):
    extensions = [
        ".jpg",
        ".jpeg",
        ".JPG",
        ".JPEG",
    ]

    for ext in extensions:
        path = class_dir / f"{image_id}{ext}"

        if path.exists():
            return path

    return None


def parse_bb_info(bb_file):
    annotations = []

    if not bb_file.exists():
        return annotations

    with bb_file.open(
        "r",
        encoding="utf-8",
        errors="ignore"
    ) as f:

        for line_number, line in enumerate(f, start=1):

            line = line.strip()

            if not line:
                continue

            parts = line.split()

            # Header hoặc dòng không hợp lệ
            if len(parts) < 5:
                continue

            try:
                image_id = parts[0]

                x1 = int(parts[1])
                y1 = int(parts[2])
                x2 = int(parts[3])
                y2 = int(parts[4])

            except ValueError:
                continue

            annotations.append({
                "image_id": image_id,
                "x1": x1,
                "y1": y1,
                "x2": x2,
                "y2": y2,
                "line_number": line_number,
            })

    return annotations


# ============================================================
# COLLECT SELECTED DATA
# ============================================================

def collect_annotations(categories):

    print_header("1. COLLECT SELECTED CLASSES")

    image_records = defaultdict(list)

    skipped_invalid = []
    missing_images = []

    total_annotations = 0

    for uec_class_id, yolo_class_id in SELECTED_CLASSES.items():

        class_dir = RAW_DATASET / str(uec_class_id)

        class_name = categories.get(
            uec_class_id,
            f"class_{uec_class_id}"
        )

        print(
            f"[SCAN] UEC {uec_class_id:3d} -> "
            f"YOLO {yolo_class_id:2d} -> {class_name}"
        )

        bb_file = class_dir / "bb_info.txt"

        annotations = parse_bb_info(bb_file)

        for ann in annotations:

            total_annotations += 1

            image_id = ann["image_id"]

            image_path = find_image(
                class_dir,
                image_id
            )

            if image_path is None:

                missing_images.append({
                    "uec_class_id": uec_class_id,
                    "image_id": image_id,
                })

                continue

            # Store source image path only once
            record = {
                "uec_class_id": uec_class_id,
                "yolo_class_id": yolo_class_id,
                "class_name": class_name,
                "image_id": image_id,
                "image_path": str(image_path),
                "x1": ann["x1"],
                "y1": ann["y1"],
                "x2": ann["x2"],
                "y2": ann["y2"],
            }

            image_records[image_id].append(record)

    print()
    print(f"Total annotation records scanned: {total_annotations}")
    print(f"Unique selected images: {len(image_records)}")
    print(f"Missing images: {len(missing_images)}")

    return image_records, skipped_invalid, missing_images


# ============================================================
# VALIDATE BOUNDING BOX
# ============================================================

def validate_annotations(image_records):

    print_header("2. VALIDATE BOUNDING BOXES")

    from PIL import Image

    valid_records = defaultdict(list)

    invalid_records = []

    broken_images = []

    image_sizes = {}

    for image_id, records in image_records.items():

        # Find one source image
        image_path = Path(records[0]["image_path"])

        try:

            with Image.open(image_path) as img:
                width, height = img.size

            image_sizes[image_id] = (width, height)

        except Exception as e:

            broken_images.append({
                "image_id": image_id,
                "image_path": str(image_path),
                "error": str(e),
            })

            continue

        for record in records:

            x1 = record["x1"]
            y1 = record["y1"]
            x2 = record["x2"]
            y2 = record["y2"]

            valid = (
                0 <= x1 < x2 <= width
                and
                0 <= y1 < y2 <= height
            )

            if not valid:

                invalid_records.append({
                    **record,
                    "width": width,
                    "height": height,
                })

                continue

            valid_records[image_id].append(record)

    print(f"Valid images: {len(valid_records)}")
    print(f"Invalid bounding boxes: {len(invalid_records)}")
    print(f"Broken images: {len(broken_images)}")

    return valid_records, invalid_records, broken_images, image_sizes


# ============================================================
# SPLIT BY UNIQUE IMAGE
# ============================================================

def split_dataset(image_records):

    print_header("3. SPLIT DATASET")

    image_ids = list(image_records.keys())

    random.seed(RANDOM_SEED)

    random.shuffle(image_ids)

    total = len(image_ids)

    train_count = int(total * TRAIN_RATIO)
    val_count = int(total * VAL_RATIO)

    train_ids = image_ids[:train_count]

    val_ids = image_ids[
        train_count:
        train_count + val_count
    ]

    test_ids = image_ids[
        train_count + val_count:
    ]

    splits = {
        "train": train_ids,
        "val": val_ids,
        "test": test_ids,
    }

    print(f"Total images : {total}")
    print(f"Train        : {len(train_ids)}")
    print(f"Validation   : {len(val_ids)}")
    print(f"Test         : {len(test_ids)}")

    return splits


# ============================================================
# YOLO CONVERSION
# ============================================================

def bbox_to_yolo(x1, y1, x2, y2, width, height):
    """
    Convert pixel bbox:
        x1, y1, x2, y2

    to YOLO normalized format:
        x_center, y_center, width, height

    All normalized values are clamped to [0, 1]
    to avoid floating-point boundary errors.
    """

    box_width = x2 - x1
    box_height = y2 - y1

    center_x = x1 + box_width / 2
    center_y = y1 + box_height / 2

    x_center_norm = center_x / width
    y_center_norm = center_y / height

    width_norm = box_width / width
    height_norm = box_height / height

    # Clamp normalized values to [0, 1]
    x_center_norm = max(0.0, min(1.0, x_center_norm))
    y_center_norm = max(0.0, min(1.0, y_center_norm))
    width_norm = max(0.0, min(1.0, width_norm))
    height_norm = max(0.0, min(1.0, height_norm))

    return (
        x_center_norm,
        y_center_norm,
        width_norm,
        height_norm,
    )

# ============================================================
# COPY IMAGES + WRITE LABELS
# ============================================================

def create_yolo_dataset(
    valid_records,
    splits,
    image_sizes
):

    print_header("4. CREATE YOLO DATASET")

    # Create directories
    for split in ["train", "val", "test"]:

        image_dir = OUTPUT_DATASET / "images" / split
        label_dir = OUTPUT_DATASET / "labels" / split

        image_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        label_dir.mkdir(
            parents=True,
            exist_ok=True
        )

    stats = {
        split: Counter()
        for split in ["train", "val", "test"]
    }

    copied_images = 0
    written_boxes = 0

    # Track duplicate target filenames
    used_output_names = {}

    for split, image_ids in splits.items():

        print()
        print(
            f"[PROCESS] {split.upper()} "
            f"({len(image_ids)} images)"
        )

        for index, image_id in enumerate(image_ids, start=1):

            records = valid_records[image_id]

            if not records:
                continue

            source_path = Path(
                records[0]["image_path"]
            )

            width, height = image_sizes[image_id]

            # Use image ID as filename
            output_name = f"{image_id}.jpg"

            if output_name in used_output_names:

                previous = used_output_names[output_name]

                if previous != str(source_path):
                    raise RuntimeError(
                        "Duplicate image ID maps to "
                        "different source images: "
                        f"{image_id}"
                    )

            used_output_names[output_name] = str(
                source_path
            )

            destination_image = (
                OUTPUT_DATASET
                / "images"
                / split
                / output_name
            )

            destination_label = (
                OUTPUT_DATASET
                / "labels"
                / split
                / f"{image_id}.txt"
            )

            shutil.copy2(
                source_path,
                destination_image
            )

            label_lines = []

            for record in records:

                (
                    x_center,
                    y_center,
                    box_width,
                    box_height,
                ) = bbox_to_yolo(
                    record["x1"],
                    record["y1"],
                    record["x2"],
                    record["y2"],
                    width,
                    height,
                )

                class_id = record["yolo_class_id"]

                label_lines.append(
                    f"{class_id} "
                    f"{x_center:.8f} "
                    f"{y_center:.8f} "
                    f"{box_width:.8f} "
                    f"{box_height:.8f}"
                )

                stats[split][class_id] += 1
                written_boxes += 1

            destination_label.write_text(
                "\n".join(label_lines) + "\n",
                encoding="utf-8"
            )

            copied_images += 1

            if index % 100 == 0:
                print(
                    f"  processed "
                    f"{index}/{len(image_ids)}"
                )

    print()
    print(f"Images copied : {copied_images}")
    print(f"Boxes written : {written_boxes}")

    return stats


# ============================================================
# DATA.YAML
# ============================================================

def create_data_yaml():

    print_header("5. CREATE DATA.YAML")

    with CONFIG_FILE.open(
        "r",
        encoding="utf-8"
    ) as f:

        class_config = json.load(f)

    names = []

    for i in range(len(SELECTED_CLASSES)):

        names.append(
            class_config[str(i)]["name"]
        )

    # Use forward slash for YAML compatibility
    dataset_path = str(
        OUTPUT_DATASET
    ).replace("\\", "/")

    yaml_content = []

    yaml_content.append(
        f"path: {dataset_path}"
    )

    yaml_content.append(
        "train: images/train"
    )

    yaml_content.append(
        "val: images/val"
    )

    yaml_content.append(
        "test: images/test"
    )

    yaml_content.append(
        f"nc: {len(names)}"
    )

    yaml_content.append("names:")

    for index, name in enumerate(names):

        yaml_content.append(
            f"  {index}: {name}"
        )

    yaml_file = OUTPUT_DATASET / "data.yaml"

    yaml_file.write_text(
        "\n".join(yaml_content) + "\n",
        encoding="utf-8"
    )

    print(f"Created: {yaml_file}")


# ============================================================
# REPORTS
# ============================================================

def create_reports(
    splits,
    stats,
    invalid_records,
    broken_images,
    categories
):

    print_header("6. CREATE REPORTS")

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # --------------------------------------------------------
    # Split report
    # --------------------------------------------------------

    split_file = (
        REPORT_DIR
        / "yolo_split_stats.csv"
    )

    with split_file.open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as f:

        writer = csv.writer(f)

        writer.writerow([
            "split",
            "images"
        ])

        for split in [
            "train",
            "val",
            "test"
        ]:

            writer.writerow([
                split,
                len(splits[split])
            ])

    # --------------------------------------------------------
    # Class report
    # --------------------------------------------------------

    class_file = (
        REPORT_DIR
        / "yolo_class_stats.csv"
    )

    with class_file.open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as f:

        writer = csv.writer(f)

        writer.writerow([
            "yolo_id",
            "uec_id",
            "class_name",
            "train_boxes",
            "val_boxes",
            "test_boxes",
            "total_boxes",
        ])

        for uec_id, yolo_id in sorted(
            SELECTED_CLASSES.items(),
            key=lambda x: x[1]
        ):

            name = categories.get(
                uec_id,
                f"class_{uec_id}"
            )

            train_boxes = stats["train"].get(
                yolo_id,
                0
            )

            val_boxes = stats["val"].get(
                yolo_id,
                0
            )

            test_boxes = stats["test"].get(
                yolo_id,
                0
            )

            writer.writerow([
                yolo_id,
                uec_id,
                name,
                train_boxes,
                val_boxes,
                test_boxes,
                train_boxes
                + val_boxes
                + test_boxes,
            ])

    # --------------------------------------------------------
    # Invalid boxes
    # --------------------------------------------------------

    invalid_file = (
        REPORT_DIR
        / "yolo_invalid_boxes.csv"
    )

    with invalid_file.open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as f:

        if invalid_records:

            fieldnames = list(
                invalid_records[0].keys()
            )

            writer = csv.DictWriter(
                f,
                fieldnames=fieldnames
            )

            writer.writeheader()
            writer.writerows(invalid_records)

        else:

            writer = csv.writer(f)
            writer.writerow([
                "No invalid bounding boxes"
            ])

    # --------------------------------------------------------
    # Broken images
    # --------------------------------------------------------

    broken_file = (
        REPORT_DIR
        / "yolo_broken_images.csv"
    )

    with broken_file.open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as f:

        if broken_images:

            fieldnames = list(
                broken_images[0].keys()
            )

            writer = csv.DictWriter(
                f,
                fieldnames=fieldnames
            )

            writer.writeheader()
            writer.writerows(broken_images)

        else:

            writer = csv.writer(f)
            writer.writerow([
                "No broken images"
            ])

    print(f"Created: {split_file}")
    print(f"Created: {class_file}")
    print(f"Created: {invalid_file}")
    print(f"Created: {broken_file}")


# ============================================================
# MAIN
# ============================================================

def main():

    print_header(
        "FoodCalorieAI - UECFOOD-256 -> YOLO CONVERTER"
    )

    print(f"Project root : {PROJECT_ROOT}")
    print(f"Raw dataset  : {RAW_DATASET}")
    print(f"Output       : {OUTPUT_DATASET}")

    # --------------------------------------------------------
    # Check raw dataset
    # --------------------------------------------------------

    if not RAW_DATASET.exists():

        raise FileNotFoundError(
            f"Không tìm thấy dataset:\n"
            f"{RAW_DATASET}"
        )

    if not CONFIG_FILE.exists():

        raise FileNotFoundError(
            f"Không tìm thấy classes.json:\n"
            f"{CONFIG_FILE}"
        )

    # --------------------------------------------------------
    # Clean previous output
    # --------------------------------------------------------

    if OUTPUT_DATASET.exists():

        print()
        print(
            "[WARNING] Output dataset đã tồn tại:"
        )

        print(OUTPUT_DATASET)

        answer = input(
            "Xóa và tạo lại? (y/n): "
        ).strip().lower()

        if answer != "y":

            print(
                "Hủy chuyển đổi."
            )

            return

        shutil.rmtree(
            OUTPUT_DATASET
        )

    # --------------------------------------------------------
    # Category
    # --------------------------------------------------------

    categories = parse_category_file()

    # --------------------------------------------------------
    # Collect
    # --------------------------------------------------------

    image_records, _, missing_images = (
        collect_annotations(categories)
    )

    # --------------------------------------------------------
    # Validate
    # --------------------------------------------------------

    (
        valid_records,
        invalid_records,
        broken_images,
        image_sizes,
    ) = validate_annotations(
        image_records
    )

    # --------------------------------------------------------
    # Split
    # --------------------------------------------------------

    splits = split_dataset(
        valid_records
    )

    # --------------------------------------------------------
    # Create YOLO
    # --------------------------------------------------------

    stats = create_yolo_dataset(
        valid_records,
        splits,
        image_sizes
    )

    # --------------------------------------------------------
    # data.yaml
    # --------------------------------------------------------

    create_data_yaml()

    # --------------------------------------------------------
    # Reports
    # --------------------------------------------------------

    create_reports(
        splits,
        stats,
        invalid_records,
        broken_images,
        categories
    )

    # --------------------------------------------------------
    # Final
    # --------------------------------------------------------

    print_header(
        "CONVERSION COMPLETED"
    )

    print(
        "YOLO dataset:"
    )

    print(
        OUTPUT_DATASET
    )

    print()

    print(
        "Structure:"
    )

    print(
        "dataset/uecfood256_yolo/"
    )

    print(
        "├── images/"
    )

    print(
        "│   ├── train/"
    )

    print(
        "│   ├── val/"
    )

    print(
        "│   └── test/"
    )

    print(
        "├── labels/"
    )

    print(
        "│   ├── train/"
    )

    print(
        "│   ├── val/"
    )

    print(
        "│   └── test/"
    )

    print(
        "└── data.yaml"
    )

    print()
    print(
        "Next step: kiểm tra YOLO dataset."
    )


if __name__ == "__main__":
    main()