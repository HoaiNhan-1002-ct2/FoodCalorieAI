from pathlib import Path

from ultralytics import YOLO


# =============================================================================
# CONFIG
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_DIR = PROJECT_ROOT / "dataset" / "uecfood256_yolo"

DATA_YAML = DATASET_DIR / "data.yaml"

MODEL_NAME = "yolo11n.pt"

PROJECT_DIR = PROJECT_ROOT / "runs" / "detect"

RUN_NAME = "foodcalorie_yolo11n"

# CPU training
DEVICE = "cpu"

# Dataset
IMAGE_SIZE = 320

# CPU-friendly batch size
BATCH_SIZE = 8

# Number of epochs for first experiment
EPOCHS = 30

# CPU worker
WORKERS = 0

# Reproducibility
SEED = 42


# =============================================================================
# MAIN
# =============================================================================

def main():

    print()
    print("=" * 80)
    print("FoodCalorieAI - YOLO11 TRAINING")
    print("=" * 80)

    print(f"Project root : {PROJECT_ROOT}")
    print(f"Dataset      : {DATA_YAML}")
    print(f"Model        : {MODEL_NAME}")
    print(f"Device       : {DEVICE}")
    print(f"Image size   : {IMAGE_SIZE}")
    print(f"Batch size   : {BATCH_SIZE}")
    print(f"Epochs       : {EPOCHS}")
    print(f"Workers      : {WORKERS}")
    print(f"Seed         : {SEED}")
    print()

    # -------------------------------------------------------------------------
    # Check dataset
    # -------------------------------------------------------------------------

    if not DATA_YAML.exists():

        print("[ERROR] data.yaml not found:")
        print(DATA_YAML)

        return

    # -------------------------------------------------------------------------
    # Load pretrained YOLO model
    # -------------------------------------------------------------------------

    print("[1] Loading pretrained YOLO11n...")

    model = YOLO(MODEL_NAME)

    print("    Model loaded successfully.")
    print()

    # -------------------------------------------------------------------------
    # Training
    # -------------------------------------------------------------------------

    print("[2] Starting training...")
    print()

    results = model.train(
        data=str(DATA_YAML),

        epochs=EPOCHS,

        imgsz=IMAGE_SIZE,

        batch=BATCH_SIZE,

        device=DEVICE,

        workers=WORKERS,

        seed=SEED,

        project=str(PROJECT_DIR),

        name=RUN_NAME,

        pretrained=True,

        patience=10,

        save=True,

        plots=True,

        verbose=True,
    )

    # -------------------------------------------------------------------------
    # Result
    # -------------------------------------------------------------------------

    print()
    print("=" * 80)
    print("TRAINING COMPLETE")
    print("=" * 80)

    print()
    print("Training result:")
    print(results)

    print()
    print("Model output directory:")
    print(
        PROJECT_DIR / RUN_NAME
    )

    print()
    print("Best model:")
    print(
        PROJECT_DIR / RUN_NAME / "weights" / "best.pt"
    )

    print()
    print("=" * 80)


if __name__ == "__main__":
    main()