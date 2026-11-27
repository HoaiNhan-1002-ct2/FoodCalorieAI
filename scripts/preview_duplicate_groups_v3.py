
from pathlib import Path
from collections import defaultdict
from PIL import Image, ImageOps, ImageDraw
import csv
import math

ROOT = Path(__file__).resolve().parents[1]

INPUT = (
    ROOT / "dataset_reports" /
    "duplicate_cleanup_plan_v3.csv"
)

OUTPUT = (
    ROOT / "dataset_reports" /
    "duplicate_group_previews"
)

OUTPUT.mkdir(parents=True, exist_ok=True)

groups = defaultdict(list)

with INPUT.open(encoding="utf-8-sig", newline="") as f:
    for row in csv.DictReader(f):
        groups[int(row["group_id"])].append(row)

CELL_W = 280
CELL_H = 240
HEADER_H = 45

GROUPS_PER_PAGE = 10
MAX_IMAGES_PER_GROUP = 4

def make_cell(row):
    image_path = Path(row["image_path"])

    cell = Image.new(
        "RGB",
        (CELL_W, CELL_H),
        "white"
    )

    draw = ImageDraw.Draw(cell)

    action = row["action"]

    header = (
        f"{row['split']} | "
        f"{'KEEP' if action == 'KEEP_CANDIDATE' else 'REVIEW'}"
    )

    draw.text((8, 5), header, fill="black")
    draw.text(
        (8, 24),
        image_path.name[:37],
        fill="black"
    )

    try:
        with Image.open(image_path) as original:
            img = ImageOps.exif_transpose(original).convert("RGB")

        img.thumbnail((
            CELL_W - 10,
            CELL_H - HEADER_H - 10
        ))

        x = (CELL_W - img.width) // 2
        y = HEADER_H + (
            CELL_H - HEADER_H - img.height
        ) // 2

        cell.paste(img, (x, y))

    except Exception as e:
        draw.text(
            (10, 100),
            f"ERROR: {str(e)[:35]}",
            fill="red"
        )

    return cell

group_ids = sorted(groups)
page_count = math.ceil(
    len(group_ids) / GROUPS_PER_PAGE
)

for page_index in range(page_count):
    selected = group_ids[
        page_index * GROUPS_PER_PAGE:
        (page_index + 1) * GROUPS_PER_PAGE
    ]

    sheet = Image.new(
        "RGB",
        (
            CELL_W * MAX_IMAGES_PER_GROUP,
            CELL_H * GROUPS_PER_PAGE
        ),
        "#dddddd"
    )

    sheet_draw = ImageDraw.Draw(sheet)

    for row_index, group_id in enumerate(selected):
        entries = sorted(
            groups[group_id],
            key=lambda x: (
                x["action"] != "KEEP_CANDIDATE",
                x["split"],
                x["image_path"]
            )
        )

        for col_index, entry in enumerate(
            entries[:MAX_IMAGES_PER_GROUP]
        ):
            cell = make_cell(entry)

            sheet.paste(
                cell,
                (
                    col_index * CELL_W,
                    row_index * CELL_H
                )
            )

        sheet_draw.text(
            (
                CELL_W * MAX_IMAGES_PER_GROUP - 85,
                row_index * CELL_H + 5
            ),
            f"Group {group_id}",
            fill="black"
        )

    output_path = (
        OUTPUT /
        f"duplicate_groups_page_{page_index + 1:02d}.jpg"
    )

    sheet.save(output_path, quality=90)

    print(
        f"Saved page {page_index + 1}/{page_count}: "
        f"{output_path.name}"
    )

print("\n=== DUPLICATE GROUP PREVIEWS ===")
print("Total groups:", len(groups))
print("Total pages:", page_count)
print("Output:", OUTPUT)
print("No dataset files were modified.")
