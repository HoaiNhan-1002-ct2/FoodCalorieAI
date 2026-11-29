import math

from PIL import Image

from backend.services.weight_service import weight_service


def estimate_food_portions(
    image: Image.Image,
    detected_foods: list
) -> dict:

    """
    Tu dong uoc luong khoi luong cho mot hoac nhieu mon.

    Mot mon:
        Du doan truc tiep tu anh goc.

    Nhieu mon:
        Du doan tong khoi luong.
        Du doan so bo tung vung Bounding Box.
        Phan bo khoi luong theo ty le.
    """

    if not detected_foods:
        return {
            "total_grams": None,
            "food_grams": [],
            "weight_source": None
        }

    image = image.convert("RGB")

    width, height = image.size

    # 1. Uoc luong tong khoi luong
    total_grams = float(
        weight_service.predict(image)
    )

    if not math.isfinite(total_grams) or total_grams <= 0:
        raise ValueError(
            "AI khong the uoc luong khoi luong hop le."
        )

    total_grams = round(total_grams, 2)

    # 2. Truong hop mot mon
    if len(detected_foods) == 1:

        return {
            "total_grams": total_grams,
            "food_grams": [total_grams],
            "weight_source": "ai"
        }

    # 3. Truong hop nhieu mon
    raw_weights = []

    for food in detected_foods:

        bbox = food["bbox"]

        coordinates = [
            float(bbox[key])
            for key in ("x1", "y1", "x2", "y2")
        ]

        if not all(
            math.isfinite(v) for v in coordinates
        ):
            raise ValueError("Invalid Bounding Box")

        x1 = max(
            0, math.floor(coordinates[0])
        )

        y1 = max(
            0, math.floor(coordinates[1])
        )

        x2 = min(
            width, math.ceil(coordinates[2])
        )

        y2 = min(
            height, math.ceil(coordinates[3])
        )

        if x2 <= x1 or y2 <= y1:
            raise ValueError("Invalid Bounding Box")

        # Cat vung anh cua tung mon
        food_image = image.crop(
            (x1, y1, x2, y2)
        )

        # Uoc luong khoi luong so bo
        predicted_grams = float(
            weight_service.predict(food_image)
        )

        if (
            not math.isfinite(predicted_grams)
            or predicted_grams <= 0
        ):
            raise ValueError(
                "Invalid food weight prediction"
            )

        raw_weights.append(predicted_grams)

    # 4. Phan bo khoi luong
    raw_total = sum(raw_weights)

    if not math.isfinite(raw_total) or raw_total <= 0:
        raise ValueError("Invalid total weight")

    # Dung don vi 0.01 gram de tranh sai so lam tron
    total_units = round(total_grams * 100)

    if total_units < len(raw_weights):
        raise ValueError("Estimated weight is too small")

    remaining_units = total_units - len(raw_weights)

    exact_units = [
        remaining_units * weight / raw_total
        for weight in raw_weights
    ]

    allocated_units = [
        1 + math.floor(value)
        for value in exact_units
    ]

    remainder = total_units - sum(allocated_units)

    order = sorted(
        range(len(raw_weights)),
        key=lambda i: exact_units[i] - math.floor(exact_units[i]),
        reverse=True
    )

    for i in order[:remainder]:
        allocated_units[i] += 1

    food_grams = [
        units / 100
        for units in allocated_units
    ]

    return {
        "total_grams": total_grams,
        "food_grams": food_grams,
        "weight_source": "ai"
    }
