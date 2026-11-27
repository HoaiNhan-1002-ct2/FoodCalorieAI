
from pathlib import Path
from collections import defaultdict
from PIL import Image, ImageOps, ImageDraw
import csv
import yaml

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "dataset" / "foodcalorie_v3"
REPORT = ROOT / "dataset_reports" / "duplicate_label_review_v3.csv"
OUTPUT = ROOT / "dataset_reports" / "label_mismatch_previews"
OUTPUT.mkdir(parents=True, exist_ok=True)

with (DATASET / "data.yaml").open(encoding="utf-8") as f:
    config = yaml.safe_load(f)

names = config["names"]
if isinstance(names, dict):
    names = {int(k): v for k, v in names.items()}
else:
    names = dict(enumerate(names))

groups = defaultdict(list)

with REPORT.open(encoding="utf-8-sig", newline="") as f:
    for row in csv.DictReader(f):
        if row["group_status"] == "CLASS_MISMATCH":
            groups[int(row["group_id"])].append(row)

CELL_W = 450
CELL_H = 380
HEADER_H = 55

def render_image(row):
    image_path = Path(row["image_path"])
    label_path = Path(row["label_path"])

    with Image.open(image_path) as original:
        img = ImageOps.exif_transpose(original).convert("RGB")

    width, height = img.size
    draw = ImageDraw.Draw(img)

    for line in label_path.read_text(encoding="utf-8").splitlines():
        parts = line.strip().split()

        if len(parts) != 5:
            continue

        class_id = int(parts[0])
        x, y, w, h = map(float, parts[1:])

        x1 = int((x - w / 2) * width)
        y1 = int((y - h / 2) * height)
        x2 = int((x + w / 2) * width)
        y2 = int((y + h / 2) * height)

        draw.rectangle(
            (x1, y1, x2, y2),
            outline="red",
            width=max(2, width // 180)
        )

        label = f"{class_id}: {names[class_id]}"
        text_y = max(0, y1 - 18)

        draw.text(
            (max(0, x1), text_y),
            label,
            fill="yellow",
            stroke_width=2,
            stroke_fill="black"
        )

    img.thumbnail((CELL_W, CELL_H - HEADER_H))

    cell = Image.new("RGB", (CELL_W, CELL_H), "white")
    x_offset = (CELL_W - img.width) // 2

    cell.paste(img, (x_offset, HEADER_H))

    cell_draw = ImageDraw.Draw(cell)
    cell_draw.text(
        (10, 8),
        f"Split: {row['split']}",
        fill="black"
    )
    cell_draw.text(
        (10, 28),
        image_path.name[:55],
        fill="black"
    )

    return cell

for group_id, rows in sorted(groups.items()):
    sheet = Image.new(
        "RGB",
        (CELL_W * len(rows), CELL_H),
        "white"
    )

    for index, row in enumerate(rows):
        cell = render_image(row)
        sheet.paste(cell, (index * CELL_W, 0))

    output_path = OUTPUT / f"group_{group_id}.jpg"
    sheet.save(output_path, quality=95)

    print(f"Saved: {output_path}")

print(f"\nTotal mismatch groups: {len(groups)}")
print("No dataset files were modified.")
