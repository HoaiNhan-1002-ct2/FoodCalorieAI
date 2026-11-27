
from pathlib import Path
from collections import defaultdict
import hashlib
import csv

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "dataset" / "foodcalorie_v3"
REPORT_DIR = ROOT / "dataset_reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

SPLITS = ("train", "val", "test")
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

def calculate_sha256(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            sha256.update(chunk)

    return sha256.hexdigest()

hash_groups = defaultdict(list)

for split in SPLITS:
    images_dir = DATASET / "images" / split

    images = sorted(
        p for p in images_dir.iterdir()
        if p.suffix.lower() in EXTENSIONS
    )

    print(f"Checking {split}: {len(images)} images")

    for image_path in images:
        image_hash = calculate_sha256(image_path)
        hash_groups[image_hash].append((split, image_path))

duplicate_groups = []
cross_split_groups = []
within_split_groups = []

for image_hash, entries in hash_groups.items():
    if len(entries) < 2:
        continue

    duplicate_groups.append((image_hash, entries))

    splits_found = {split for split, _ in entries}

    if len(splits_found) > 1:
        cross_split_groups.append((image_hash, entries))
    else:
        within_split_groups.append((image_hash, entries))

report_path = REPORT_DIR / "duplicate_images_v3.csv"

with open(report_path, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow([
        "sha256", "split", "image_path", "duplicate_type"
    ])

    for image_hash, entries in duplicate_groups:
        duplicate_type = (
            "cross_split"
            if len({split for split, _ in entries}) > 1
            else "within_split"
        )

        for split, image_path in entries:
            writer.writerow([
                image_hash,
                split,
                str(image_path),
                duplicate_type
            ])

print("\n=== DUPLICATE IMAGE CHECK ===")
print(f"Total images: {sum(len(v) for v in hash_groups.values())}")
print(f"Unique hashes: {len(hash_groups)}")
print(f"Duplicate groups: {len(duplicate_groups)}")
print(f"Cross-split duplicate groups: {len(cross_split_groups)}")
print(f"Within-split duplicate groups: {len(within_split_groups)}")

print("\n=== CROSS-SPLIT EXAMPLES ===")

for image_hash, entries in cross_split_groups[:10]:
    print(f"\nHash: {image_hash[:16]}...")
    for split, image_path in entries:
        print(f"  {split}: {image_path.name}")

print(f"\nReport saved to: {report_path}")

if cross_split_groups:
    print("\nWARNING: Cross-split duplicates detected.")
else:
    print("\nNo exact cross-split duplicates detected.")
