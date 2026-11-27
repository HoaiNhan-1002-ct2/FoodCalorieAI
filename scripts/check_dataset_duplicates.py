
from pathlib import Path
from collections import defaultdict
import hashlib

DATASET = Path("dataset/foodcalorie_v2")
SPLITS = ["train", "val", "test"]
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

hashes = defaultdict(list)

for split in SPLITS:
    image_dir = DATASET / "images" / split

    images = [
        p for p in image_dir.iterdir()
        if p.is_file() and p.suffix.lower() in EXTENSIONS
    ]

    print(f"\nChecking {split}: {len(images)} images")

    for image_path in images:
        file_hash = hashlib.sha256()

        with image_path.open("rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                file_hash.update(chunk)

        hashes[file_hash.hexdigest()].append(
            (split, str(image_path))
        )

print("\n========== DUPLICATE REPORT ==========")

duplicate_groups = 0
cross_split_groups = 0

for paths in hashes.values():
    if len(paths) <= 1:
        continue

    duplicate_groups += 1

    splits_found = {split for split, _ in paths}

    if len(splits_found) > 1:
        cross_split_groups += 1
        print("\nCross-split duplicate:")
        for split, path in paths:
            print(f"  [{split}] {path}")

print("\n========== FINAL RESULT ==========")
print("Duplicate groups:", duplicate_groups)
print("Cross-split duplicate groups:", cross_split_groups)

if cross_split_groups == 0:
    print("PASS: No exact cross-split duplicates detected.")
else:
    print("WARNING: Cross-split duplicates detected.")
