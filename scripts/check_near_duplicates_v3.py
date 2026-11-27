
from pathlib import Path
from collections import defaultdict
from itertools import combinations
from PIL import Image, ImageOps
import imagehash
import csv

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "dataset" / "foodcalorie_v3"
REPORT = ROOT / "dataset_reports" / "near_duplicates_v3.csv"

SPLITS = ("train", "val", "test")
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

# pHash uses 64 bits by default.
# A distance <= 5 indicates strong visual similarity,
# but manual review is still required.
THRESHOLD = 5

records = []
errors = []

for split in SPLITS:
    folder = DATASET / "images" / split

    files = sorted(
        p for p in folder.iterdir()
        if p.suffix.lower() in EXTENSIONS
    )

    print(f"Processing {split}: {len(files)} images", flush=True)

    for path in files:
        try:
            with Image.open(path) as img:
                img = ImageOps.exif_transpose(img)
                phash = imagehash.phash(img.convert("RGB"))

            records.append((split, path, int(str(phash), 16)))

        except Exception as exc:
            errors.append((str(path), str(exc)))

# Use BK-tree to avoid comparing every image pair.
class BKTree:
    def __init__(self):
        self.root = None

    @staticmethod
    def distance(a, b):
        return (a ^ b).bit_count()

    def add(self, value, index):
        if self.root is None:
            self.root = [value, [index], {}]
            return

        node = self.root

        while True:
            d = self.distance(value, node[0])

            if d == 0:
                node[1].append(index)
                return

            child = node[2].get(d)

            if child is None:
                node[2][d] = [value, [index], {}]
                return

            node = child

    def search(self, value, threshold):
        results = []
        if self.root is None:
            return results

        stack = [self.root]

        while stack:
            node = stack.pop()
            d = self.distance(value, node[0])

            if d <= threshold:
                results.extend(
                    (index, d) for index in node[1]
                )

            low = d - threshold
            high = d + threshold

            for edge_distance, child in node[2].items():
                if low <= edge_distance <= high:
                    stack.append(child)

        return results

tree = BKTree()
pairs = []

for index, (split, path, phash) in enumerate(records):
    matches = tree.search(phash, THRESHOLD)

    for other_index, distance in matches:
        other_split, other_path, _ = records[other_index]

        # Cross-split matches matter most for data leakage.
        if split != other_split:
            pairs.append((
                distance,
                other_split,
                str(other_path),
                split,
                str(path),
            ))

    tree.add(phash, index)

pairs.sort(key=lambda item: item[0])

REPORT.parent.mkdir(parents=True, exist_ok=True)

with open(REPORT, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow([
        "phash_distance",
        "split_1",
        "image_1",
        "split_2",
        "image_2",
    ])
    writer.writerows(pairs)

print("\n=== NEAR DUPLICATE CHECK ===")
print(f"Images processed: {len(records)}")
print(f"Cross-split candidate pairs: {len(pairs)}")
print(f"Image read errors: {len(errors)}")

print("\nFirst 15 candidate pairs:")
for row in pairs[:15]:
    print(row)

for path, error in errors[:10]:
    print("READ ERROR:", path, error)

print(f"\nReport saved to: {REPORT}")
print("Review candidates manually before removing any images.")
