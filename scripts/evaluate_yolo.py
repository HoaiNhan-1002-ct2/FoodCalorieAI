from pathlib import Path
from ultralytics import YOLO


# ============================================================
# FoodCalorieAI - YOLO TEST EVALUATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

MODEL_PATH = (
    PROJECT_ROOT
    / "runs"
    / "detect"
    / "foodcalorie_yolo11n"
    / "weights"
    / "best.pt"
)

DATA_YAML = (
    PROJECT_ROOT
    / "dataset"
    / "uecfood256_yolo"
    / "data.yaml"
)

PROJECT_DIR = PROJECT_ROOT / "runs" / "detect"
RUN_NAME = "foodcalorie_yolo11n_test"

IMAGE_SIZE = 320
BATCH_SIZE = 8
DEVICE = "cpu"
WORKERS = 0


def main():

    print("=" * 80)
    print("FoodCalorieAI - YOLO TEST EVALUATION")
    print("=" * 80)

    print(f"Project root : {PROJECT_ROOT}")
    print(f"Model        : {MODEL_PATH}")
    print(f"Dataset      : {DATA_YAML}")
    print()

    if not MODEL_PATH.exists():
        print("ERROR: best.pt not found!")
        return

    if not DATA_YAML.exists():
        print("ERROR: data.yaml not found!")
        return

    # --------------------------------------------------------
    # Load model
    # --------------------------------------------------------

    print("[1] Loading trained model...")

    model = YOLO(str(MODEL_PATH))

    print("Model loaded successfully.")
    print()

    # --------------------------------------------------------
    # Evaluate TEST dataset
    # --------------------------------------------------------

    print("[2] Evaluating TEST dataset...")
    print()

    metrics = model.val(
        data=str(DATA_YAML),
        split="test",
        imgsz=IMAGE_SIZE,
        batch=BATCH_SIZE,
        device=DEVICE,
        workers=WORKERS,
        project=str(PROJECT_DIR),
        name=RUN_NAME,
        plots=True,
        verbose=True
    )

    # --------------------------------------------------------
    # Extract metrics
    # --------------------------------------------------------

    print()
    print("=" * 80)
    print("TEST RESULTS")
    print("=" * 80)

    try:
        print(f"Precision     : {metrics.box.mp:.4f}")
        print(f"Recall        : {metrics.box.mr:.4f}")
        print(f"mAP@50        : {metrics.box.map50:.4f}")
        print(f"mAP@50-95     : {metrics.box.map:.4f}")
    except Exception as e:
        print("Could not read summary metrics:", e)

    print()
    print("=" * 80)
    print("EVALUATION COMPLETED")
    print("=" * 80)

    print()
    print("Evaluation output:")
    print(PROJECT_DIR / RUN_NAME)

    print()
    print("Important files will include:")
    print("- confusion_matrix.png")
    print("- confusion_matrix_normalized.png")
    print("- BoxF1_curve.png")
    print("- BoxP_curve.png")
    print("- BoxPR_curve.png")
    print("- BoxR_curve.png")


if __name__ == "__main__":
    main()