import os
import io
import csv
import json
import math
import random
import statistics
import time

from pathlib import Path
from collections import Counter
from uuid import uuid4

os.environ["DB_NAME"] = "foodcalorieai_test"

from PIL import Image
from sqlalchemy import text
from ultralytics import YOLO
from fastapi.testclient import TestClient

from backend.main import app
from backend.core.database import engine
from backend.core.config import (
    YOLO_MODEL_PATH,
    WEIGHT_MODEL_PATH,
    NUTRITION_CSV_PATH,
)

OUTPUT = Path("evaluation/system_testing")
OUTPUT.mkdir(parents=True, exist_ok=True)

EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
NUTRIENTS = ("calories", "protein", "carbs", "fat")

results = []
image_results = []


def run_test(name, function):
    start = time.perf_counter()

    try:
        function()
        status = "PASS"
        error = ""
    except Exception as exc:
        status = "FAIL"
        error = f"{type(exc).__name__}: {exc}"

    elapsed = round(
        (time.perf_counter() - start) * 1000, 2
    )

    results.append({
        "test": name,
        "status": status,
        "elapsed_ms": elapsed,
        "error": error,
    })

    print(f"[{status}] {name} ({elapsed} ms)")

    if error:
        print("  Error:", error)


def require_status(response, expected):
    assert response.status_code == expected, (
        f"Expected {expected}, "
        f"got {response.status_code}: "
        f"{response.text[:300]}"
    )


def count_history():
    with engine.connect() as conn:
        return conn.execute(
            text("SELECT COUNT(*) FROM analysis_history")
        ).scalar()


assert engine.url.database == "foodcalorieai_test"

with engine.connect() as conn:
    assert conn.execute(
        text("SELECT DATABASE()")
    ).scalar() == "foodcalorieai_test"


print("=== STEP 136.4.2 ===")
print("Database isolation: PASS")

with open(
    NUTRITION_CSV_PATH,
    encoding="utf-8-sig",
    newline=""
) as f:
    rows = list(csv.DictReader(f))

nutrition = {
    row["food_name"].strip().lower(): row
    for row in rows
}

real_images = sorted(
    p for p in Path(
        "test_images/multi_food_comparison"
    ).iterdir()
    if p.suffix.lower() in EXTENSIONS
)

dataset_images = sorted(
    p for p in Path(
        "dataset/foodcalorie_v3_kaggle/images/test"
    ).iterdir()
    if p.suffix.lower() in EXTENSIONS
)

assert len(real_images) == 10
assert len(dataset_images) >= 20

selected = random.Random(42).sample(
    dataset_images, 20
)

samples = [
    ("real_food", p) for p in real_images
] + [
    ("dataset_test", p) for p in selected
]

print("Real food images:", len(real_images))
print("Dataset images:", len(selected))

blank = io.BytesIO()
Image.new(
    "RGB", (640, 640), "white"
).save(blank, format="PNG")

blank_bytes = blank.getvalue()


def check_models():
    assert Path(YOLO_MODEL_PATH).is_file()
    assert Path(WEIGHT_MODEL_PATH).is_file()

    model = YOLO(str(YOLO_MODEL_PATH))

    names = {
        str(name).strip().lower()
        for name in model.names.values()
    }

    assert len(names) == 50
    assert len(rows) == 50
    assert len(nutrition) == 50
    assert names == set(nutrition)

    print("  YOLO classes:", len(names))
    print("  Nutrition coverage: 50/50")


def predict(
    client, content, filename="test.png",
    headers=None, confidence=0.25,
    mime="image/png"
):
    return client.post(
        "/api/predict-nutrition",
        params={"confidence": confidence},
        files={
            "file": (filename, content, mime)
        },
        headers=headers or {},
    )


def validate_prediction(data):
    foods = data["foods"]
    count = data["total_detected"]

    assert count == len(foods)

    if count == 0:
        assert data["nutrition_status"] == (
            "no_food_detected"
        )

        assert data["total_estimated_grams"] is None
        assert data["weight_source"] is None

        for key in NUTRIENTS:
            assert data["total_" + key] is None

        return

    assert data["nutrition_status"] == "calculated"
    assert data["weight_source"] == "ai"

    total_grams = data["total_estimated_grams"]

    assert math.isfinite(total_grams)
    assert total_grams > 0

    gram_sum = 0
    nutrient_sums = {key: 0 for key in NUTRIENTS}

    for food in foods:
        name = food["name"].strip().lower()
        grams = food["estimated_grams"]
        confidence = food["confidence"]

        assert name in nutrition
        assert math.isfinite(grams)
        assert grams > 0
        assert 0 <= confidence <= 1

        gram_sum += grams

        calculated = food["nutrition"]
        assert calculated is not None

        for key in NUTRIENTS:
            value = calculated[key]

            assert math.isfinite(value)
            assert value >= 0

            per_100g = float(
                nutrition[name][key + "_per_100g"]
            )

            expected = round(
                per_100g * grams / 100, 2
            )

            assert abs(value - expected) <= 0.02

            nutrient_sums[key] += value

    assert abs(gram_sum - total_grams) <= 0.02

    for key in NUTRIENTS:
        actual = data["total_" + key]
        expected = nutrient_sums[key]

        assert math.isfinite(actual)
        assert abs(actual - expected) <= 0.02


def encode_image(path):
    max_bytes = 10 * 1024**2

    with Image.open(path) as image:
        rgb = image.convert("RGB")

        buffer = io.BytesIO()
        rgb.save(buffer, format="PNG")

        content = buffer.getvalue()

        if len(content) <= max_bytes:
            return content

        original_size = rgb.size
        original_bytes = len(content)

        rgb.thumbnail(
            (1920, 1920),
            Image.Resampling.LANCZOS
        )

        buffer = io.BytesIO()

        rgb.save(
            buffer,
            format="PNG",
            optimize=True
        )

        content = buffer.getvalue()

        assert len(content) <= max_bytes, (
            "Normalized image exceeds upload limit"
        )

        print(
            "  Image normalized:",
            path.name,
            "| Original:", original_size,
            "| New:", rgb.size,
            "| Before MB:",
            round(original_bytes / 1024**2, 2),
            "| After MB:",
            round(len(content) / 1024**2, 2)
        )

        return content


def check_image(client, group, path):
    content = encode_image(path)

    start = time.perf_counter()

    response = predict(
        client,
        content,
        path.stem + ".png"
    )

    elapsed = round(
        (time.perf_counter() - start) * 1000, 2
    )

    record = {
        "group": group,
        "image": str(path),
        "http_status": response.status_code,
        "response_ms": elapsed,
        "status": "FAIL",
    }

    try:
        require_status(response, 200)

        data = response.json()

        validate_prediction(data)

        assert data["saved_to_history"] is False
        assert data["analysis_id"] is None

        names = [
            food["name"] for food in data["foods"]
        ]

        record.update({
            "status": "PASS",
            "total_detected": data["total_detected"],
            "food_names": names,
            "repeated_class": (
                len(names) != len(set(names))
            ),
            "total_grams": data["total_estimated_grams"],
            "total_calories": data["total_calories"],
            "nutrition_status": data["nutrition_status"],
        })

        print(
            "  Detected:", data["total_detected"],
            "| Grams:", data["total_estimated_grams"],
            "| API:", elapsed, "ms"
        )

    except Exception as exc:
        record["error"] = str(exc)
        raise

    finally:
        image_results.append(record)


def check_blank(client):
    response = predict(client, blank_bytes)

    require_status(response, 200)

    data = response.json()

    validate_prediction(data)

    assert data["total_detected"] == 0
    assert data["saved_to_history"] is False


def check_invalid(
    client, content, filename, mime,
    expected, confidence=0.25
):
    response = predict(
        client, content, filename,
        confidence=confidence, mime=mime
    )

    require_status(response, expected)


def register_user(client):
    email = f"ai-test-{uuid4().hex}@example.com"
    password = "FoodAITest@2026"

    response = client.post(
        "/api/auth/register",
        json={
            "full_name": "AI Test User",
            "email": email,
            "password": password,
        }
    )

    require_status(response, 201)

    response = client.post(
        "/api/auth/login",
        json={
            "email": email,
            "password": password,
        }
    )

    require_status(response, 200)

    return {
        "Authorization": (
            "Bearer " + response.json()["access_token"]
        )
    }


def check_authenticated_history(client):
    candidates = [
        item for item in image_results
        if item["status"] == "PASS"
        and item["total_detected"] > 0
    ]

    assert candidates, "No successful food image"

    path = Path(candidates[0]["image"])
    content = encode_image(path)

    user_a = register_user(client)
    user_b = register_user(client)

    before = count_history()

    for headers, sequence in [
        (user_a, 1),
        (user_a, 2),
        (user_b, 1),
    ]:
        response = predict(
            client, content, headers=headers
        )

        require_status(response, 200)

        data = response.json()
        validate_prediction(data)

        assert data["saved_to_history"] is True
        assert data["analysis_id"] is not None

        for food in data["foods"]:
            assert food["food_id"] > 0

        detail = client.get(
            f"/api/history/{data['analysis_id']}",
            headers=headers
        )

        require_status(detail, 200)

        saved = detail.json()

        assert saved["user_sequence"] == sequence
        assert saved["total_detected"] == (
            data["total_detected"]
        )

        assert len(saved["foods"]) == len(data["foods"])

        assert abs(
            saved["total_estimated_grams"]
            - data["total_estimated_grams"]
        ) <= 0.02

        for key in NUTRIENTS:
            assert abs(
                saved["total_" + key]
                - data["total_" + key]
            ) <= 0.02

        other = (
            user_b if headers == user_a else user_a
        )

        require_status(
            client.get(
                f"/api/history/{data['analysis_id']}",
                headers=other
            ),
            404
        )

    assert count_history() == before + 3

    print("  User A sequences: 1, 2")
    print("  User B sequences: 1")
    print("  History data isolation: PASS")


print("\n=== MODEL VALIDATION ===")

run_test(
    "AI_MODEL_CLASS_NUTRITION_COVERAGE",
    check_models
)

with TestClient(
    app, raise_server_exceptions=False
) as client:

    print("\n=== WARMUP ===")

    warmup = predict(client, blank_bytes)

    print("Warmup HTTP:", warmup.status_code)

    before_guest = count_history()

    print("\n=== BLANK IMAGE ===")

    run_test(
        "AI_NO_FOOD",
        lambda: check_blank(client)
    )

    print("\n=== IMAGE PIPELINE TESTS ===")

    for index, (group, path) in enumerate(samples, 1):
        run_test(
            f"AI_IMAGE_{index:02d}_{group}",
            lambda: check_image(client, group, path)
        )

    print("\n=== INVALID INPUT TESTS ===")

    invalid_cases = [
        ("INVALID_MIME", b"hello",
         "test.txt", "text/plain", 400, 0.25),

        ("EMPTY_FILE", b"",
         "empty.png", "image/png", 400, 0.25),

        ("CORRUPTED_IMAGE", b"invalid image",
         "broken.png", "image/png", 400, 0.25),

        ("CONFIDENCE_TOO_LOW", blank_bytes,
         "test.png", "image/png", 422, 0),

        ("CONFIDENCE_TOO_HIGH", blank_bytes,
         "test.png", "image/png", 422, 1.1),

        ("OVERSIZED_FILE", b"x" * (10 * 1024**2 + 1),
         "large.png", "image/png", 413, 0.25),
    ]

    for name, content, filename, mime, expected, conf in invalid_cases:
        run_test(
            "AI_" + name,
            lambda: check_invalid(
                client, content, filename,
                mime, expected, conf
            )
        )

    def check_guest():
        assert count_history() == before_guest

    run_test(
        "AI_GUEST_NO_HISTORY",
        check_guest
    )

    print("\n=== AUTHENTICATED AI TESTS ===")

    run_test(
        "AI_HISTORY_AND_USER_SEQUENCE",
        lambda: check_authenticated_history(client)
    )


passed_images = [
    item for item in image_results
    if item["status"] == "PASS"
]

counts = Counter(
    "no_food" if item["total_detected"] == 0
    else "single_food" if item["total_detected"] == 1
    else "multiple_foods"
    for item in passed_images
)

repeated = sum(
    item["repeated_class"]
    for item in passed_images
)

times = sorted(
    item["response_ms"]
    for item in passed_images
)

summary = {
    "total_tests": len(results),
    "passed": sum(
        r["status"] == "PASS" for r in results
    ),
    "failed": sum(
        r["status"] == "FAIL" for r in results
    ),
    "image_count": len(samples),
    "image_passed": len(passed_images),
    "no_food_images": counts["no_food"],
    "single_food_images": counts["single_food"],
    "multiple_food_images": counts["multiple_foods"],
    "repeated_class_images": repeated,
}

if times:
    summary["mean_response_ms"] = round(
        statistics.mean(times), 2
    )

    summary["median_response_ms"] = round(
        statistics.median(times), 2
    )

    summary["p95_response_ms"] = times[
        math.ceil(len(times) * 0.95) - 1
    ]

    summary["min_response_ms"] = min(times)
    summary["max_response_ms"] = max(times)


report = {
    "summary": summary,
    "tests": results,
    "images": image_results,
}

(OUTPUT / "ai_pipeline_results.json").write_text(
    json.dumps(
        report, indent=2, ensure_ascii=False
    ),
    encoding="utf-8"
)

with (OUTPUT / "ai_image_results.csv").open(
    "w", encoding="utf-8-sig", newline=""
) as f:
    fields = sorted({
        key
        for item in image_results
        for key in item
    })

    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(image_results)

print("\n=== AI TEST SUMMARY ===")

for key, value in summary.items():
    print(f"{key}: {value}")

print("\n=== COVERAGE CHECK ===")

for name in (
    "single_food", "multiple_foods"
):
    print(
        name + ":",
        "COVERED" if counts[name] else "NOT COVERED"
    )

print(
    "Repeated class:",
    "COVERED" if repeated else "NOT COVERED"
)

print("\nResults saved:", OUTPUT)
print("=== END STEP 136.4.2 ===")

raise SystemExit(1 if summary["failed"] else 0)
