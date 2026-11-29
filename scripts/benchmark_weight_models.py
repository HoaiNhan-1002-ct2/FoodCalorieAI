import csv
import json
import time
import statistics
import math
from pathlib import Path

import torch
import torch.nn as nn

from PIL import Image
from torchvision import transforms
from torchvision.models import efficientnet_b0, resnet18


ROOT = Path(__file__).resolve().parents[1]
MODELS_DIR = ROOT / "models"

OUTPUT_DIR = ROOT / "evaluation" / "weight_benchmark"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

DEVICE = torch.device("cpu")

torch.set_num_threads(4)
torch.manual_seed(42)

WARMUP = 5
REPEATS = 3
MAX_IMAGES = 20

print("=" * 60)
print("STEP 132.3 - WEIGHT MODEL BENCHMARK")
print("=" * 60)

print("Device:", DEVICE)
print("PyTorch:", torch.__version__)
print("CPU threads:", torch.get_num_threads())


# ==========================================
# 1. IMAGE PREPROCESSING
# ==========================================

transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])


# ==========================================
# 2. LOAD TEST IMAGES
# ==========================================

extensions = {".jpg", ".jpeg", ".png", ".webp"}

image_dirs = [
    ROOT / "dataset" / "foodcalorie_v3_kaggle" / "images" / "test",
    ROOT / "dataset" / "foodcalorie_v3_kaggle" / "test" / "images",
    ROOT / "dataset" / "real_food"
]

image_paths = []

for folder in image_dirs:
    if folder.exists():
        image_paths = sorted([
            p for p in folder.rglob("*")
            if p.is_file()
            and p.suffix.lower() in extensions
        ])

        if image_paths:
            break

if not image_paths:
    image_paths = [
        p for p in [
            ROOT / "food.jpg",
            ROOT / "test_food.png",
            ROOT / "data" / "test_food.png"
        ]
        if p.exists()
    ]

assert image_paths, "No test images found!"

# Select images across the sorted list
if len(image_paths) > MAX_IMAGES:
    indexes = [
        round(i * (len(image_paths) - 1) / (MAX_IMAGES - 1))
        for i in range(MAX_IMAGES)
    ]

    image_paths = [image_paths[i] for i in indexes]

samples = []

for path in image_paths:
    with Image.open(path) as image:
        tensor = transform(
            image.convert("RGB")
        ).unsqueeze(0)

    samples.append((path, tensor))

print("\nTest images:", len(samples))


# ==========================================
# 3. BUILD MODEL ARCHITECTURE
# ==========================================

def build_model(model_name):

    if model_name == "EfficientNet-B0":

        model = efficientnet_b0(weights=None)

        in_features = model.classifier[1].in_features

        model.classifier = nn.Sequential(
            nn.Dropout(p=0.3),
            nn.Linear(in_features, 128),
            nn.ReLU(),
            nn.Dropout(p=0.2),
            nn.Linear(128, 1)
        )

    elif model_name == "ResNet18":

        model = resnet18(weights=None)

        in_features = model.fc.in_features

        model.fc = nn.Sequential(
            nn.Dropout(p=0.3),
            nn.Linear(in_features, 128),
            nn.ReLU(),
            nn.Dropout(p=0.2),
            nn.Linear(128, 1)
        )

    else:
        raise ValueError("Unknown model")

    return model


# ==========================================
# 4. BENCHMARK FUNCTION
# ==========================================

@torch.inference_mode()
def benchmark(model_name, checkpoint_path):

    print("\n" + "=" * 60)
    print("BENCHMARK:", model_name)
    print("=" * 60)

    assert checkpoint_path.exists()

    model = build_model(model_name)

    checkpoint = torch.load(
        checkpoint_path,
        map_location=DEVICE,
        weights_only=True
    )

    model.load_state_dict(
        checkpoint["model_state_dict"],
        strict=True
    )

    target_scale = checkpoint.get(
        "target_scale", 100.0
    )

    model.to(DEVICE)
    model.eval()

    parameters = sum(
        p.numel() for p in model.parameters()
    )

    weights_bytes = sum(
        tensor.numel() * tensor.element_size()
        for tensor in model.state_dict().values()
    )

    print("Parameters:", f"{parameters:,}")
    print("Target scale:", target_scale)

    # Warm-up
    print("Warming up...")

    for _ in range(WARMUP):
        model(samples[0][1])

    times = []
    predictions = []

    print("Running benchmark...")

    for path, tensor in samples:

        image_times = []

        for _ in range(REPEATS):

            start = time.perf_counter()

            output = model(tensor)

            grams = (
                output.squeeze().item()
                * target_scale
            )

            elapsed_ms = (
                time.perf_counter() - start
            ) * 1000

            assert math.isfinite(grams)

            grams = round(max(0.0, grams), 2)

            times.append(elapsed_ms)
            image_times.append(elapsed_ms)

        avg_image_time = statistics.mean(image_times)

        predictions.append({
            "model": model_name,
            "image": str(path.relative_to(ROOT)),
            "predicted_grams": grams,
            "inference_ms": round(avg_image_time, 4)
        })

        print(
            f"{path.name}: "
            f"{grams:.2f} g | "
            f"{avg_image_time:.2f} ms"
        )

    avg_ms = statistics.mean(times)

    sorted_times = sorted(times)
    p95_index = math.ceil(0.95 * len(times)) - 1

    result = {
        "model": model_name,
        "device": str(DEVICE),
        "cpu_threads": torch.get_num_threads(),
        "test_images": len(samples),
        "inference_runs": len(times),
        "parameters": parameters,
        "checkpoint_mib": round(
            checkpoint_path.stat().st_size / 1024**2,
            4
        ),
        "weights_mib": round(
            weights_bytes / 1024**2,
            4
        ),
        "mean_ms": round(avg_ms, 4),
        "median_ms": round(
            statistics.median(times), 4
        ),
        "p95_ms": round(
            sorted_times[p95_index], 4
        ),
        "min_ms": round(min(times), 4),
        "max_ms": round(max(times), 4),
        "fps": round(1000 / avg_ms, 4)
    }

    return result, predictions


# ==========================================
# 5. RUN BOTH MODELS
# ==========================================

models = [
    (
        "EfficientNet-B0",
        MODELS_DIR / "efficientnet_b0_weight_v2_best.pth"
    ),
    (
        "ResNet18",
        MODELS_DIR / "resnet18_weight_best.pth"
    )
]

results = []
all_predictions = []

for model_name, checkpoint_path in models:

    result, predictions = benchmark(
        model_name,
        checkpoint_path
    )

    results.append(result)
    all_predictions.extend(predictions)


# ==========================================
# 6. EXPORT RESULTS
# ==========================================

json_path = OUTPUT_DIR / "benchmark_results.json"

with json_path.open("w", encoding="utf-8") as f:
    json.dump(results, f, indent=4)

csv_path = OUTPUT_DIR / "benchmark_results.csv"

with csv_path.open(
    "w",
    encoding="utf-8-sig",
    newline=""
) as f:

    writer = csv.DictWriter(
        f,
        fieldnames=list(results[0].keys())
    )

    writer.writeheader()
    writer.writerows(results)

prediction_path = OUTPUT_DIR / "benchmark_predictions.csv"

with prediction_path.open(
    "w",
    encoding="utf-8-sig",
    newline=""
) as f:

    writer = csv.DictWriter(
        f,
        fieldnames=list(all_predictions[0].keys())
    )

    writer.writeheader()
    writer.writerows(all_predictions)


# ==========================================
# 7. PRINT COMPARISON
# ==========================================

print("\n" + "=" * 60)
print("FINAL BENCHMARK COMPARISON")
print("=" * 60)

for result in results:

    print("\nModel:", result["model"])

    for key, value in result.items():
        if key != "model":
            print(f"{key}: {value}")

fastest = min(
    results,
    key=lambda x: x["mean_ms"]
)

print("\nFastest model:", fastest["model"])

print("\nSaved results:")
print(json_path)
print(csv_path)
print(prediction_path)

print("\nSTEP 132.3 COMPLETED")
