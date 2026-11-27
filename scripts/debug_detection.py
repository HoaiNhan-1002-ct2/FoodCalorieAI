from pathlib import Path
from ultralytics import YOLO


PROJECT_ROOT = Path(__file__).resolve().parent.parent

MODEL_PATH = (
    PROJECT_ROOT
    / "runs"
    / "detect"
    / "foodcalorie_yolo11n"
    / "weights"
    / "best.pt"
)

IMAGE_PATH = (
    PROJECT_ROOT
    / "data"
    / "test_food.png"
)


def main():

    model = YOLO(str(MODEL_PATH))

    print("=" * 70)
    print("YOLO DETECTION DEBUG")
    print("=" * 70)

    results = model.predict(
        source=str(IMAGE_PATH),

        # Rất thấp chỉ để debug
        conf=0.001,

        # Giữ nhiều prediction
        max_det=100,

        # Lưu ảnh có bounding box
        save=True,

        project=str(
            PROJECT_ROOT / "runs" / "debug"
        ),

        name="test_food",

        verbose=True
    )

    print()
    print("=" * 70)
    print("RAW DETECTIONS")
    print("=" * 70)

    for result in results:

        if len(result.boxes) == 0:
            print("No detections.")
            continue

        for i, box in enumerate(
            result.boxes,
            start=1
        ):

            class_id = int(
                box.cls[0]
            )

            confidence = float(
                box.conf[0]
            )

            food_name = model.names[
                class_id
            ]

            bbox = (
                box.xyxy[0]
                .cpu()
                .tolist()
            )

            print()
            print(f"[{i}]")
            print(
                f"Class      : {food_name}"
            )
            print(
                f"Class ID   : {class_id}"
            )
            print(
                f"Confidence : {confidence:.6f}"
            )
            print(
                f"BBox       : "
                f"{[round(x, 2) for x in bbox]}"
            )


if __name__ == "__main__":
    main()