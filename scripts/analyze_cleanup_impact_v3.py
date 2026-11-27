
import csv
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "dataset" / "foodcalorie_v3"
REPORTS = ROOT / "dataset_reports"

PLAN = REPORTS / "duplicate_cleanup_plan_revised_v3.csv"
OUTPUT = REPORTS / "cleanup_impact_v3.csv"

SPLITS = ("train", "val", "test")
NUM_CLASSES = 50


def normalize_path(path):
    path = Path(path)
    if not path.is_absolute():
        path = ROOT / path
    return path.resolve()


def read_class_counts(label_path):
    counts = Counter()

    with label_path.open(
        "r", encoding="utf-8"
    ) as f:
        for line in f:
            parts = line.strip().split()
            if not parts:
                continue

            class_id = int(parts[0])

            if not 0 <= class_id < NUM_CLASSES:
                raise ValueError(
                    f"Invalid class {class_id}: {label_path}"
                )

            counts[class_id] += 1

    return counts


with PLAN.open(
    "r", encoding="utf-8-sig", newline=""
) as f:
    plan = list(csv.DictReader(f))

quarantine = set()

for row in plan:
    if row["final_action"] == "QUARANTINE_CANDIDATE":
        quarantine.add(
            normalize_path(row["image_path"])
        )

before = defaultdict(Counter)
after = defaultdict(Counter)

images_before = Counter()
images_after = Counter()
images_removed = Counter()

for split in SPLITS:
    image_dir = DATASET / "images" / split
    label_dir = DATASET / "labels" / split

    for image in image_dir.iterdir():
        if not image.is_file():
            continue

        if image.suffix.lower() not in {
            ".jpg", ".jpeg", ".png", ".webp"
        }:
            continue

        label = label_dir / (image.stem + ".txt")

        if not label.exists():
            raise FileNotFoundError(label)

        class_counts = read_class_counts(label)

        images_before[split] += 1
        before[split].update(class_counts)

        if image.resolve() in quarantine:
            images_removed[split] += 1
        else:
            images_after[split] += 1
            after[split].update(class_counts)


OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT.open(
    "w", encoding="utf-8-sig", newline=""
) as f:
    writer = csv.writer(f)

    writer.writerow([
        "split",
        "class_id",
        "boxes_before",
        "boxes_after",
        "boxes_removed",
        "removal_percent",
    ])

    for split in SPLITS:
        for class_id in range(NUM_CLASSES):
            old = before[split][class_id]
            new = after[split][class_id]
            removed = old - new

            percent = (
                round(removed / old * 100, 2)
                if old else 0
            )

            writer.writerow([
                split,
                class_id,
                old,
                new,
                removed,
                percent,
            ])


print("=== CLEANUP IMPACT ANALYSIS ===")

for split in SPLITS:
    print(f"\n{split.upper()}")
    print("Images before:", images_before[split])
    print("Images after:", images_after[split])
    print("Images removed:", images_removed[split])

    print(
        "Boxes before:",
        sum(before[split].values())
    )
    print(
        "Boxes after:",
        sum(after[split].values())
    )

print("\n=== CLASSES LOSING ALL BOXES ===")

lost_classes = []

for split in SPLITS:
    for class_id in range(NUM_CLASSES):
        if (
            before[split][class_id] > 0
            and after[split][class_id] == 0
        ):
            lost_classes.append((split, class_id))
            print(
                f"{split}: class {class_id}"
            )

if not lost_classes:
    print("None")

print("\n=== CLASSES LOSING >= 20% BOXES ===")

high_loss = []

for split in SPLITS:
    for class_id in range(NUM_CLASSES):
        old = before[split][class_id]
        new = after[split][class_id]

        if old == 0:
            continue

        percent = (old - new) / old * 100

        if percent >= 20:
            high_loss.append(
                (split, class_id, round(percent, 2))
            )

for split, class_id, percent in high_loss:
    print(
        f"{split}: class {class_id} "
        f"- {percent}% removed"
    )

if not high_loss:
    print("None")

print("\nReport saved:", OUTPUT)
print("No dataset files were modified.")
