
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw, ImageFont
import csv
import math

ROOT = Path(__file__).resolve().parents[1]

REPORT = ROOT / "dataset_reports" / "near_duplicates_v3.csv"
OUTPUT = ROOT / "dataset_reports" / "near_duplicate_previews"

OUTPUT.mkdir(parents=True, exist_ok=True)

MAX_PAIRS = 40
PAIRS_PER_SHEET = 10

IMAGE_W = 300
IMAGE_H = 230
TEXT_H = 65
MARGIN = 12

with open(REPORT, newline="", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))

# The original report is already sorted by distance.
rows = rows[:MAX_PAIRS]

def make_thumbnail(path):
    with Image.open(path) as img:
        img = ImageOps.exif_transpose(img).convert("RGB")
        img.thumbnail((IMAGE_W, IMAGE_H))

        canvas = Image.new(
            "RGB", (IMAGE_W, IMAGE_H), "white"
        )

        x = (IMAGE_W - img.width) // 2
        y = (IMAGE_H - img.height) // 2

        canvas.paste(img, (x, y))
        return canvas

sheet_count = math.ceil(len(rows) / PAIRS_PER_SHEET)

for sheet_index in range(sheet_count):
    batch = rows[
        sheet_index * PAIRS_PER_SHEET:
        (sheet_index + 1) * PAIRS_PER_SHEET
    ]

    row_height = IMAGE_H + TEXT_H

    sheet = Image.new(
        "RGB",
        (IMAGE_W * 2 + MARGIN * 3,
         row_height * len(batch) + MARGIN * (len(batch) + 1)),
        "white"
    )

    draw = ImageDraw.Draw(sheet)

    for i, row in enumerate(batch):
        y = MARGIN + i * (row_height + MARGIN)

        image1 = make_thumbnail(Path(row["image_1"]))
        image2 = make_thumbnail(Path(row["image_2"]))

        x1 = MARGIN
        x2 = IMAGE_W + MARGIN * 2

        sheet.paste(image1, (x1, y))
        sheet.paste(image2, (x2, y))

        pair_number = sheet_index * PAIRS_PER_SHEET + i + 1

        text_y = y + IMAGE_H + 5

        draw.text(
            (x1, text_y),
            f"Pair {pair_number} | {row['split_1']} | "
            f"pHash={row['phash_distance']}",
            fill="black"
        )

        draw.text(
            (x1, text_y + 20),
            Path(row["image_1"]).name[:42],
            fill="black"
        )

        draw.text(
            (x2, text_y),
            f"Pair {pair_number} | {row['split_2']}",
            fill="black"
        )

        draw.text(
            (x2, text_y + 20),
            Path(row["image_2"]).name[:42],
            fill="black"
        )

    output_file = OUTPUT / (
        f"near_duplicates_sheet_{sheet_index + 1:02d}.jpg"
    )

    sheet.save(output_file, quality=90)

    print(f"Saved: {output_file}")

print(f"\nTotal candidate pairs previewed: {len(rows)}")
print(f"Total sheets: {sheet_count}")
