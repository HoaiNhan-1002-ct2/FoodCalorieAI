
from pathlib import Path
from collections import defaultdict, Counter
import csv

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "dataset_reports" / "near_duplicates_v3.csv"
OUTPUT = ROOT / "dataset_reports" / "near_duplicate_groups_v3.csv"

parent = {}

def find(x):
    parent.setdefault(x, x)
    if parent[x] != x:
        parent[x] = find(parent[x])
    return parent[x]

def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        parent[rb] = ra

with INPUT.open(encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

split_by_path = {}
distance_by_path = defaultdict(list)

for row in rows:
    a = row["image_1"]
    b = row["image_2"]
    d = int(row["phash_distance"])

    split_by_path[a] = row["split_1"]
    split_by_path[b] = row["split_2"]

    union(a, b)

    distance_by_path[a].append(d)
    distance_by_path[b].append(d)

groups = defaultdict(list)

for path in split_by_path:
    groups[find(path)].append(path)

sorted_groups = sorted(
    groups.values(),
    key=lambda g: (-len(g), sorted(g)[0])
)

with OUTPUT.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "group_id",
        "group_size",
        "split",
        "image_path",
        "minimum_phash_distance",
    ])

    for group_id, group in enumerate(sorted_groups, 1):
        for path in sorted(group):
            writer.writerow([
                group_id,
                len(group),
                split_by_path[path],
                path,
                min(distance_by_path[path]),
            ])

print("=== NEAR DUPLICATE GROUPS ===")
print("Candidate pairs:", len(rows))
print("Connected groups:", len(sorted_groups))
print("Unique affected images:", len(split_by_path))

size_counts = Counter(len(g) for g in sorted_groups)

print("\nGroup sizes:")
for size, count in sorted(size_counts.items()):
    print(f"  {size} images: {count} groups")

print("\nLargest 10 groups:")
for index, group in enumerate(sorted_groups[:10], 1):
    split_counts = Counter(split_by_path[p] for p in group)
    print(
        f"  Group {index}: {len(group)} images, "
        f"splits={dict(split_counts)}"
    )

print(f"\nReport saved to: {OUTPUT}")
print("No files were modified.")
