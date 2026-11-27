
from pathlib import Path
from collections import Counter
import shutil
import yaml

ROOT = Path(__file__).resolve().parents[1]

OLD_DATASET = ROOT / "dataset" / "foodcalorie_v2"
NEW_DATASET = ROOT / "dataset_sources" / "viet_nam_foods_v3"
OUTPUT = ROOT / "dataset" / "foodcalorie_v3"

# Do not overwrite an existing V3 dataset.
if OUTPUT.exists():
    raise SystemExit(
        f"Output already exists: {OUTPUT}\n"
        "Please inspect it before creating another version."
    )

with open(OLD_DATASET / "data.yaml", encoding="utf-8") as f:
    old_config = yaml.safe_load(f)

with open(NEW_DATASET / "data.yaml", encoding="utf-8") as f:
    new_config = yaml.safe_load(f)

def normalize_names(names):
    if isinstance(names, list):
        return list(names)
    return [names[i] if i in names else names[str(i)]
            for i in range(len(names))]

old_names = normalize_names(old_config["names"])
new_names = normalize_names(new_config["names"])

assert len(old_names) == 34
assert len(new_names) == 20

ADDED_NAMES = [
    "banh_beo",
    "banh_bot_loc",
    "banh_chung",
    "banh_tet",
    "banh_trang_nuong",
    "banh_trung_thu",
    "bun_bo_hue",
    "bun_dau_mam_tom",
    "com_lam",
    "cua_hap",
    "goi_cuon",
    "nui_xao",
    "oc_buoi_hap",
    "rau_muong_xao",
    "thit_kho_tau",
    "xoi_xeo",
]

FINAL_NAMES = old_names + ADDED_NAMES

CLASS_MAP = {
    0: 27,
    1: 34,
    2: 35,
    3: 36,
    4: 31,
    5: 37,
    6: 38,
    7: 39,
    8: 40,
    9: 41,
    10: 4,
    11: 42,
    12: 43,
    13: 44,
    14: 45,
    15: 46,
    16: None,  # Exclude pho
    17: 47,
    18: 48,
    19: 49,
}

EXPECTED_SOURCE_NAMES = {
    0: "banh_bao",
    4: "banh_mi",
    10: "com_chien",
    16: "pho",
}

for source_id, expected_name in EXPECTED_SOURCE_NAMES.items():
    assert new_names[source_id] == expected_name

assert len(FINAL_NAMES) == 50
assert set(CLASS_MAP) == set(range(20))

SPLITS = {
    "train": ("train", "train"),
    "val": ("val", "valid"),
    "test": ("test", "test"),
}

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

stats = Counter()

def find_old_directory(split, kind):
    # Existing V2 layout: images/train, labels/train
    return OLD_DATASET / kind / split

def validate_label_line(line, file_path):
    parts = line.strip().split()

    if len(parts) != 5:
        raise ValueError(
            f"Invalid YOLO label in {file_path}: {line}"
        )

    class_id = int(parts[0])
    coords = [float(value) for value in parts[1:]]

    if not all(0 <= value <= 1 for value in coords):
        raise ValueError(
            f"Invalid coordinates in {file_path}: {line}"
        )

    if coords[2] <= 0 or coords[3] <= 0:
        raise ValueError(
            f"Invalid box size in {file_path}: {line}"
        )

    return class_id, parts[1:]

def write_image_and_labels(
    image_path, label_path, output_split,
    prefix, is_roboflow
):
    if not label_path.exists():
        raise FileNotFoundError(label_path)

    output_images = OUTPUT / "images" / output_split
    output_labels = OUTPUT / "labels" / output_split

    new_lines = []

    for line in label_path.read_text(
        encoding="utf-8"
    ).splitlines():
        if not line.strip():
            continue

        class_id, coords = validate_label_line(
            line, label_path
        )

        if is_roboflow:
            if class_id not in CLASS_MAP:
                raise ValueError(
                    f"Unknown source class: {class_id}"
                )

            target_id = CLASS_MAP[class_id]

            if target_id is None:
                stats["excluded_pho_boxes"] += 1
                continue
        else:
            if not 0 <= class_id < 34:
                raise ValueError(
                    f"Invalid V2 class ID: {class_id}"
                )
            target_id = class_id

        new_lines.append(
            f"{target_id} {' '.join(coords)}"
        )

    # Skip Roboflow images with no remaining labels.
    if is_roboflow and not new_lines:
        stats["skipped_roboflow_images"] += 1
        return

    output_name = f"{prefix}_{image_path.stem}"

    destination_image = (
        output_images / (output_name + image_path.suffix.lower())
    )
    destination_label = (
        output_labels / (output_name + ".txt")
    )

    if destination_image.exists() or destination_label.exists():
        raise FileExistsError(
            f"Duplicate output name: {output_name}"
        )

    shutil.copy2(image_path, destination_image)

    destination_label.write_text(
        "\n".join(new_lines) + ("\n" if new_lines else ""),
        encoding="utf-8"
    )

    stats[f"{output_split}_images"] += 1
    stats[f"{output_split}_boxes"] += len(new_lines)

for split in SPLITS:
    for kind in ("images", "labels"):
        (OUTPUT / kind / split).mkdir(
            parents=True, exist_ok=True
        )

try:
    for output_split, (old_split, new_split) in SPLITS.items():
        old_images = find_old_directory(old_split, "images")
        old_labels = find_old_directory(old_split, "labels")

        for image_path in sorted(old_images.iterdir()):
            if image_path.suffix.lower() not in IMAGE_EXTENSIONS:
                continue

            label_path = old_labels / (
                image_path.stem + ".txt"
            )

            write_image_and_labels(
                image_path,
                label_path,
                output_split,
                prefix="v2",
                is_roboflow=False
            )

        new_images = NEW_DATASET / new_split / "images"
        new_labels = NEW_DATASET / new_split / "labels"

        for image_path in sorted(new_images.iterdir()):
            if image_path.suffix.lower() not in IMAGE_EXTENSIONS:
                continue

            label_path = new_labels / (
                image_path.stem + ".txt"
            )

            write_image_and_labels(
                image_path,
                label_path,
                output_split,
                prefix="rf3",
                is_roboflow=True
            )

    config = {
        "path": str(OUTPUT.resolve()).replace("\\", "/"),
        "train": "images/train",
        "val": "images/val",
        "test": "images/test",
        "nc": 50,
        "names": FINAL_NAMES,
    }

    with open(OUTPUT / "data.yaml", "w", encoding="utf-8") as f:
        yaml.safe_dump(
            config,
            f,
            allow_unicode=True,
            sort_keys=False
        )

    print("\n=== FOODCALORIE V3 MERGE COMPLETE ===")
    print(f"Output: {OUTPUT}")
    print(f"Classes: {len(FINAL_NAMES)}")

    for split in ("train", "val", "test"):
        print(
            f"{split}: "
            f"{stats[f'{split}_images']} images, "
            f"{stats[f'{split}_boxes']} boxes"
        )

    print(
        "Excluded pho boxes:",
        stats["excluded_pho_boxes"]
    )
    print(
        "Skipped Roboflow images:",
        stats["skipped_roboflow_images"]
    )

except Exception:
    print(
        "\nMerge interrupted. Output may be incomplete:",
        OUTPUT
    )
    raise
