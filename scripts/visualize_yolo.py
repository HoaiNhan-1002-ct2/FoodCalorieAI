from pathlib import Path
import random
import cv2


# =============================================================================
# CONFIG
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_DIR = PROJECT_ROOT / "dataset" / "uecfood256_yolo"

IMAGE_DIR = DATASET_DIR / "images" / "train"
LABEL_DIR = DATASET_DIR / "labels" / "train"

OUTPUT_DIR = PROJECT_ROOT / "reports" / "yolo_visualization"

NUM_IMAGES = 20

RANDOM_SEED = 42


# =============================================================================
# CLASS NAMES
# =============================================================================

CLASS_NAMES = [
    "rice",
    "pork cutlet on rice",
    "beef curry",
    "sushi",
    "fried rice",
    "toast",
    "hamburger",
    "pizza",
    "sandwiches",
    "udon noodle",
    "soba noodle",
    "ramen noodle",
    "spaghetti",
    "jiaozi",
    "fried chicken",
    "steak",
    "egg sunny-side up",
    "green salad",
    "beef bowl",
    "french fries",
]


# =============================================================================
# DRAW FUNCTIONS
# =============================================================================

def draw_label(image, text, x, y):
    """
    Draw class name above bounding box.
    """

    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.55
    thickness = 1

    (text_width, text_height), baseline = cv2.getTextSize(
        text,
        font,
        font_scale,
        thickness
    )

    # Keep text inside image
    y = max(y, text_height + baseline + 4)

    cv2.rectangle(
        image,
        (x, y - text_height - baseline - 4),
        (x + text_width + 6, y),
        (0, 255, 0),
        -1
    )

    cv2.putText(
        image,
        text,
        (x + 3, y - baseline - 2),
        font,
        font_scale,
        (0, 0, 0),
        thickness,
        cv2.LINE_AA
    )


def draw_yolo_boxes(image, label_path):
    """
    Read YOLO annotation and draw bounding boxes.
    """

    if not label_path.exists():
        return 0

    height, width = image.shape[:2]

    count = 0

    with open(label_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    for line in lines:

        line = line.strip()

        if not line:
            continue

        parts = line.split()

        if len(parts) != 5:
            continue

        try:
            class_id = int(parts[0])

            x_center = float(parts[1])
            y_center = float(parts[2])
            box_width = float(parts[3])
            box_height = float(parts[4])

        except ValueError:
            continue

        # ---------------------------------------------------------------------
        # YOLO normalized coordinates
        # ---------------------------------------------------------------------

        x_center_pixel = x_center * width
        y_center_pixel = y_center * height

        box_width_pixel = box_width * width
        box_height_pixel = box_height * height

        x1 = int(x_center_pixel - box_width_pixel / 2)
        y1 = int(y_center_pixel - box_height_pixel / 2)

        x2 = int(x_center_pixel + box_width_pixel / 2)
        y2 = int(y_center_pixel + box_height_pixel / 2)

        # ---------------------------------------------------------------------
        # Clamp coordinates to image
        # ---------------------------------------------------------------------

        x1 = max(0, min(x1, width - 1))
        y1 = max(0, min(y1, height - 1))

        x2 = max(0, min(x2, width - 1))
        y2 = max(0, min(y2, height - 1))

        # ---------------------------------------------------------------------
        # Class name
        # ---------------------------------------------------------------------

        if 0 <= class_id < len(CLASS_NAMES):
            class_name = CLASS_NAMES[class_id]
        else:
            class_name = f"class_{class_id}"

        label = f"{class_id}: {class_name}"

        # ---------------------------------------------------------------------
        # Draw bounding box
        # ---------------------------------------------------------------------

        cv2.rectangle(
            image,
            (x1, y1),
            (x2, y2),
            (0, 255, 0),
            2
        )

        draw_label(
            image,
            label,
            x1,
            y1
        )

        count += 1

    return count


# =============================================================================
# MAIN
# =============================================================================

def main():

    print()
    print("=" * 80)
    print("FoodCalorieAI - YOLO BOUNDING BOX VISUALIZATION")
    print("=" * 80)

    print(f"Project root : {PROJECT_ROOT}")
    print(f"Image folder : {IMAGE_DIR}")
    print(f"Label folder : {LABEL_DIR}")
    print(f"Output folder: {OUTPUT_DIR}")
    print()

    # -------------------------------------------------------------------------
    # Check folders
    # -------------------------------------------------------------------------

    if not IMAGE_DIR.exists():

        print("[ERROR] Image folder not found:")
        print(IMAGE_DIR)
        return

    if not LABEL_DIR.exists():

        print("[ERROR] Label folder not found:")
        print(LABEL_DIR)
        return

    # -------------------------------------------------------------------------
    # Create output directory
    # -------------------------------------------------------------------------

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # -------------------------------------------------------------------------
    # Find images
    # -------------------------------------------------------------------------

    image_files = []

    extensions = [
        "*.jpg",
        "*.jpeg",
        "*.png",
        "*.JPG",
        "*.JPEG",
        "*.PNG",
    ]

    for extension in extensions:
        image_files.extend(IMAGE_DIR.glob(extension))

    image_files = sorted(set(image_files))

    if not image_files:

        print("[ERROR] No images found.")
        return

    # -------------------------------------------------------------------------
    # Random selection
    # -------------------------------------------------------------------------

    random.seed(RANDOM_SEED)

    num_select = min(
        NUM_IMAGES,
        len(image_files)
    )

    selected_images = random.sample(
        image_files,
        num_select
    )

    print(f"Total train images : {len(image_files)}")
    print(f"Images selected    : {num_select}")
    print()

    # -------------------------------------------------------------------------
    # Process images
    # -------------------------------------------------------------------------

    total_boxes = 0
    processed = 0

    for index, image_path in enumerate(selected_images, start=1):

        print(
            f"[{index:02d}/{num_select:02d}] "
            f"{image_path.name}"
        )

        # -------------------------------------------------------------
        # Read image
        # -------------------------------------------------------------

        image = cv2.imread(
            str(image_path)
        )

        if image is None:

            print("    [WARNING] Cannot read image.")
            continue

        # -------------------------------------------------------------
        # Find label
        # -------------------------------------------------------------

        label_path = LABEL_DIR / f"{image_path.stem}.txt"

        # -------------------------------------------------------------
        # Draw boxes
        # -------------------------------------------------------------

        box_count = draw_yolo_boxes(
            image,
            label_path
        )

        total_boxes += box_count

        # -------------------------------------------------------------
        # Add information header
        # -------------------------------------------------------------

        info = f"{image_path.name} | Boxes: {box_count}"

        cv2.rectangle(
            image,
            (0, 0),
            (min(image.shape[1], 700), 32),
            (255, 255, 255),
            -1
        )

        cv2.putText(
            image,
            info,
            (8, 22),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (0, 0, 0),
            1,
            cv2.LINE_AA
        )

        # -------------------------------------------------------------
        # Save
        # -------------------------------------------------------------

        output_path = OUTPUT_DIR / image_path.name

        cv2.imwrite(
            str(output_path),
            image
        )

        print(
            f"    Boxes : {box_count}"
        )

        print(
            f"    Saved : {output_path}"
        )

        processed += 1

    # -------------------------------------------------------------------------
    # Summary
    # -------------------------------------------------------------------------

    print()
    print("=" * 80)
    print("VISUALIZATION COMPLETE")
    print("=" * 80)

    print(f"Images processed : {processed}")
    print(f"Total boxes      : {total_boxes}")
    print()
    print(f"Output directory:")
    print(OUTPUT_DIR)

    print("=" * 80)


if __name__ == "__main__":
    main()