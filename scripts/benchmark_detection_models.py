import os

os.environ["OMP_NUM_THREADS"] = "4"
os.environ["MKL_NUM_THREADS"] = "4"

import csv
import json
import random
import time
import platform
from pathlib import Path

import cv2
import numpy as np
import torch
import ultralytics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from ultralytics import YOLO


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "evaluation" / "detection_benchmark"

OUTPUT.mkdir(parents=True, exist_ok=True)

SEED = 42
NUM_IMAGES = 30
REPEATS = 3
WARMUP = 5
IMAGE_SIZE = 640
CONFIDENCE = 0.25
IOU = 0.7
THREADS = 4

torch.set_num_threads(THREADS)
torch.set_num_interop_threads(1)
cv2.setNumThreads(1)

random.seed(SEED)
np.random.seed(SEED)
torch.manual_seed(SEED)

MODEL_PATHS = {
    "YOLO11n": ROOT / "models/foodcalorie_yolo11n_50classes_best.pt",
    "YOLO26n": ROOT / "models/foodcalorie_yolo26n_50classes_best.pt",
}

METRICS_PATH = (
    ROOT
    / "training_results/yolo11n_50classes"
    / "yolo11n_test_metrics.json"
)

with METRICS_PATH.open(encoding="utf-8-sig") as f:
    metrics11 = json.load(f)

ACCURACY = {
    "YOLO11n": {
        "precision": metrics11["precision"],
        "recall": metrics11["recall"],
        "mAP50": metrics11["mAP50"],
        "mAP50_95": metrics11["mAP50_95"],
    },
    "YOLO26n": {
        "precision": 0.848141,
        "recall": 0.814696,
        "mAP50": 0.869594,
        "mAP50_95": 0.670519,
    },
}

print("=== STEP 131.5: DETECTION BENCHMARK ===")

print("\n=== ENVIRONMENT ===")
print("Platform:", platform.platform())
print("Processor:", platform.processor())
print("PyTorch:", torch.__version__)
print("Ultralytics:", ultralytics.__version__)
print("Device: CPU")
print("Threads:", torch.get_num_threads())

candidates = [
    ROOT / "dataset/foodcalorie_v3_kaggle/images/test",
    ROOT / "dataset/foodcalorie_v3_kaggle/test/images",
]

test_dir = None

for candidate in candidates:
    if candidate.is_dir():
        test_dir = candidate
        break

if test_dir is None:
    raise SystemExit("ERROR: Test image directory not found")

extensions = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

image_paths = sorted(
    p for p in test_dir.rglob("*")
    if p.is_file() and p.suffix.lower() in extensions
)

print("\n=== TEST DATASET ===")
print("Directory:", test_dir)
print("Available images:", len(image_paths))

if len(image_paths) < NUM_IMAGES:
    raise SystemExit("ERROR: Not enough test images")

selected_paths = random.Random(SEED).sample(
    image_paths, NUM_IMAGES
)

images = []

for path in selected_paths:
    image = cv2.imdecode(
        np.fromfile(str(path), dtype=np.uint8),
        cv2.IMREAD_COLOR
    )

    if image is None:
        raise SystemExit(f"ERROR: Cannot read {path}")

    images.append((path, image))

print("Selected images:", len(images))

models = {}
model_info = {}

print("\n=== LOAD MODELS ===")

for name, path in MODEL_PATHS.items():
    if not path.exists():
        raise SystemExit(f"ERROR: Missing model {path}")

    model = YOLO(str(path))
    model.to("cpu")

    models[name] = model

    model_info[name] = {
        "classes": len(model.names),
        "parameters": sum(
            p.numel() for p in model.model.parameters()
        ),
        "size_mib": path.stat().st_size / 1024**2,
    }

    print(name, model_info[name])

if models["YOLO11n"].names != models["YOLO26n"].names:
    raise SystemExit("ERROR: Class mapping mismatch")

predict_options = {
    "imgsz": IMAGE_SIZE,
    "conf": CONFIDENCE,
    "iou": IOU,
    "device": "cpu",
    "batch": 1,
    "half": False,
    "max_det": 300,
    "verbose": False,
    "save": False,
}

print("\n=== WARMUP ===")

for name, model in models.items():
    for i in range(WARMUP):
        model.predict(
            source=images[i % len(images)][1],
            **predict_options
        )

    print(name, "warmup completed")

records = []
model_names = list(models.keys())

print("\n=== BENCHMARK ===")

with torch.inference_mode():
    for repeat in range(REPEATS):
        print(f"\nRepeat {repeat + 1}/{REPEATS}")

        for index, (path, image) in enumerate(images):
            order = (
                model_names
                if (index + repeat) % 2 == 0
                else model_names[::-1]
            )

            for name in order:
                start = time.perf_counter()

                result = models[name].predict(
                    source=image.copy(),
                    **predict_options
                )[0]

                elapsed_ms = (
                    time.perf_counter() - start
                ) * 1000

                speed = result.speed or {}

                records.append({
                    "model": name,
                    "repeat": repeat + 1,
                    "image": str(path.relative_to(ROOT)),
                    "latency_ms": elapsed_ms,
                    "preprocess_ms": speed.get("preprocess"),
                    "inference_ms": speed.get("inference"),
                    "postprocess_ms": speed.get("postprocess"),
                    "detections": (
                        len(result.boxes)
                        if result.boxes is not None
                        else 0
                    ),
                })

            if (index + 1) % 10 == 0:
                print(f"Processed {index + 1}/{NUM_IMAGES}")

summary = []

for name in model_names:
    rows = [r for r in records if r["model"] == name]

    latency = np.array(
        [r["latency_ms"] for r in rows],
        dtype=float
    )

    if len(latency) != NUM_IMAGES * REPEATS:
        raise SystemExit("ERROR: Incorrect benchmark count")

    if not np.all(np.isfinite(latency)) or np.any(latency <= 0):
        raise SystemExit("ERROR: Invalid latency")

    mean_ms = float(np.mean(latency))

    summary.append({
        "model": name,
        **model_info[name],
        **ACCURACY[name],
        "images": NUM_IMAGES,
        "runs": len(rows),
        "mean_ms": mean_ms,
        "median_ms": float(np.median(latency)),
        "p95_ms": float(np.percentile(latency, 95)),
        "min_ms": float(np.min(latency)),
        "max_ms": float(np.max(latency)),
        "fps": 1000 / mean_ms,
        "mean_detections": float(np.mean(
            [r["detections"] for r in rows]
        )),
    })


def save_csv(path, rows):
    with path.open(
        "w", encoding="utf-8-sig", newline=""
    ) as f:
        writer = csv.DictWriter(
            f, fieldnames=list(rows[0].keys())
        )
        writer.writeheader()
        writer.writerows(rows)


save_csv(OUTPUT / "benchmark_details.csv", records)
save_csv(OUTPUT / "model_comparison.csv", summary)

metadata = {
    "device": "cpu",
    "processor": platform.processor(),
    "torch": torch.__version__,
    "ultralytics": ultralytics.__version__,
    "threads": THREADS,
    "image_size": IMAGE_SIZE,
    "confidence": CONFIDENCE,
    "iou": IOU,
    "seed": SEED,
    "warmup": WARMUP,
    "repeats": REPEATS,
    "test_directory": str(test_dir),
    "available_test_images": len(image_paths),
    "selected_images": [
        str(p.relative_to(ROOT)) for p in selected_paths
    ],
    "accuracy_source": {
        "YOLO11n": str(METRICS_PATH),
        "YOLO26n": "Previously recorded Kaggle test metrics",
    },
    "results": summary,
}

with (OUTPUT / "model_comparison.json").open(
    "w", encoding="utf-8"
) as f:
    json.dump(metadata, f, indent=4, ensure_ascii=False)

print("\n=== GENERATE CHARTS ===")

labels = [
    "Precision",
    "Recall",
    "mAP@50",
    "mAP@50-95",
]

keys = [
    "precision",
    "recall",
    "mAP50",
    "mAP50_95",
]

x = np.arange(len(labels))
width = 0.35

colors = {
    "YOLO11n": "#2563eb",
    "YOLO26n": "#f59e0b",
}

fig, ax = plt.subplots(figsize=(10, 6))

for i, row in enumerate(summary):
    values = [row[key] * 100 for key in keys]

    bars = ax.bar(
        x + (i - 0.5) * width,
        values,
        width,
        label=row["model"],
        color=colors[row["model"]]
    )

    ax.bar_label(
        bars,
        fmt="%.2f%%",
        padding=3,
        fontsize=9
    )

ax.set_xticks(x, labels)
ax.set_ylim(0, 105)
ax.set_ylabel("Score (%)")
ax.set_title("FoodCalorieAI - Detection Accuracy Comparison")
ax.legend()
ax.grid(axis="y", alpha=0.2)

fig.tight_layout()
fig.savefig(
    OUTPUT / "accuracy_comparison.png",
    dpi=300,
    bbox_inches="tight"
)
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 6))

speed_keys = ["mean_ms", "median_ms", "p95_ms"]
speed_labels = ["Mean", "Median", "P95"]
x = np.arange(len(speed_keys))

for i, row in enumerate(summary):
    values = [row[key] for key in speed_keys]

    bars = ax.bar(
        x + (i - 0.5) * width,
        values,
        width,
        label=row["model"],
        color=colors[row["model"]]
    )

    ax.bar_label(bars, fmt="%.2f", padding=3)

ax.set_xticks(x, speed_labels)
ax.set_ylabel("Latency (ms)")
ax.set_title("FoodCalorieAI - CPU Latency Comparison")
ax.legend()
ax.grid(axis="y", alpha=0.2)
ax.margins(y=0.15)

fig.tight_layout()
fig.savefig(
    OUTPUT / "speed_comparison.png",
    dpi=300,
    bbox_inches="tight"
)
plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 5))

bars = ax.bar(
    [r["model"] for r in summary],
    [r["parameters"] / 1e6 for r in summary],
    color=[colors[r["model"]] for r in summary]
)

ax.bar_label(bars, fmt="%.4f", padding=3)
ax.set_ylabel("Parameters (millions)")
ax.set_title("FoodCalorieAI - Model Complexity")
ax.margins(y=0.15)

fig.tight_layout()
fig.savefig(
    OUTPUT / "parameters_comparison.png",
    dpi=300,
    bbox_inches="tight"
)
plt.close(fig)

print("\n=== FINAL COMPARISON ===")

for row in summary:
    print(f"\n{row['model']}")
    print("Classes:", row["classes"])
    print("Parameters:", row["parameters"])
    print(f"Size: {row['size_mib']:.4f} MiB")
    print(f"Precision: {row['precision'] * 100:.4f}%")
    print(f"Recall: {row['recall'] * 100:.4f}%")
    print(f"mAP50: {row['mAP50'] * 100:.4f}%")
    print(f"mAP50-95: {row['mAP50_95'] * 100:.4f}%")
    print("Runs:", row["runs"])
    print(f"Mean: {row['mean_ms']:.4f} ms")
    print(f"Median: {row['median_ms']:.4f} ms")
    print(f"P95: {row['p95_ms']:.4f} ms")
    print(f"Min: {row['min_ms']:.4f} ms")
    print(f"Max: {row['max_ms']:.4f} ms")
    print(f"FPS: {row['fps']:.4f}")

print("\n=== OUTPUT FILES ===")

for path in sorted(OUTPUT.iterdir()):
    if path.is_file():
        print(path.name)

print("\nSTEP 131.5 COMPLETED")
