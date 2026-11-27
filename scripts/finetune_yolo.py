from pathlib import Path
from ultralytics import YOLO

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Model FoodCalorieAI đã train trước đó
MODEL_PATH = (
    PROJECT_ROOT
    / "runs"
    / "detect"
    / "foodcalorie_yolo11n"
    / "weights"
    / "best.pt"
)

# Dataset 8 ảnh mới
DATA_PATH = (
    PROJECT_ROOT
    / "dataset"
    / "finetune"
    / "data.yaml"
)

PROJECT_DIR = PROJECT_ROOT / "runs" / "detect"
RUN_NAME = "foodcalorie_finetune"


def main():

    print("=" * 70)
    print("FOODCALORIEAI - YOLO11 FINETUNE")
    print("=" * 70)

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Old model not found:\n{MODEL_PATH}"
        )

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset config not found:\n{DATA_PATH}"
        )

    print(f"Model   : {MODEL_PATH}")
    print(f"Dataset : {DATA_PATH}")
    print()

    # Load model đã train trước đó
    model = YOLO(str(MODEL_PATH))

    print("Model classes:")
    print(model.names)
    print()

    # Fine-tune
    results = model.train(
        data=str(DATA_PATH),

        epochs=20,
        imgsz=320,
        batch=4,

        device="cpu",
        workers=0,

        # Learning rate nhỏ vì đây là fine-tuning
        lr0=0.001,

        # Augmentation nhẹ
        degrees=5.0,
        translate=0.05,
        scale=0.10,
        fliplr=0.5,

        project=str(PROJECT_DIR),
        name=RUN_NAME,

        exist_ok=False,
        patience=10,
        verbose=True,
    )

    print()
    print("=" * 70)
    print("FINETUNE COMPLETED")
    print("=" * 70)
    print(f"Results: {results.save_dir}")


if __name__ == "__main__":
    main()