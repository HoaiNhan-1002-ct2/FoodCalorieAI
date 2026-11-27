from pathlib import Path

import torch
import ultralytics
from ultralytics import YOLO


# =============================================================================
# CONFIG
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_DIR = PROJECT_ROOT / "dataset" / "uecfood256_yolo"

DATA_YAML = DATASET_DIR / "data.yaml"


# =============================================================================
# MAIN
# =============================================================================

def main():

    print()
    print("=" * 80)
    print("FoodCalorieAI - YOLO ENVIRONMENT CHECK")
    print("=" * 80)

    # -------------------------------------------------------------------------
    # Project
    # -------------------------------------------------------------------------

    print(f"Project root : {PROJECT_ROOT}")
    print(f"Dataset      : {DATASET_DIR}")
    print(f"data.yaml    : {DATA_YAML}")
    print()

    # -------------------------------------------------------------------------
    # Ultralytics
    # -------------------------------------------------------------------------

    print("[1] ULTRALYTICS")

    print(
        f"Version      : {ultralytics.__version__}"
    )

    print()

    # -------------------------------------------------------------------------
    # PyTorch
    # -------------------------------------------------------------------------

    print("[2] PYTORCH")

    print(
        f"Version      : {torch.__version__}"
    )

    print(
        f"CUDA         : {torch.cuda.is_available()}"
    )

    print(
        f"CPU threads  : {torch.get_num_threads()}"
    )

    print()

    # -------------------------------------------------------------------------
    # Dataset
    # -------------------------------------------------------------------------

    print("[3] DATASET")

    if DATA_YAML.exists():

        print("data.yaml    : OK")

    else:

        print("data.yaml    : NOT FOUND")
        return

    print()

    # -------------------------------------------------------------------------
    # Load YOLO model
    # -------------------------------------------------------------------------

    print("[4] YOLO MODEL")

    try:

        print("Loading YOLO model...")

        model = YOLO("yolo11n.pt")

        print("Model        : yolo11n.pt")
        print("Status       : LOADED")

    except Exception as e:

        print("Status       : FAILED")
        print()
        print("Error:")
        print(e)

        return

    print()

    # -------------------------------------------------------------------------
    # Model information
    # -------------------------------------------------------------------------

    print("[5] MODEL INFO")

    try:

        model.info()

    except Exception as e:

        print("Could not display model info:")
        print(e)

    print()

    print("=" * 80)
    print("YOLO ENVIRONMENT CHECK COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    main()