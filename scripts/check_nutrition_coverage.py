
from ultralytics import YOLO

from backend.core.config import YOLO_MODEL_PATH
from backend.services.nutrition_service import load_nutrition_data


def main():
    model = YOLO(str(YOLO_MODEL_PATH))
    nutrition_data = load_nutrition_data()

    missing = []
    matched = []

    print(f"=== KIEM TRA DU LIEU DINH DUONG {len(model.names)} LOP ===")
    print(f"Model: {YOLO_MODEL_PATH}")
    print(f"So lop YOLO: {len(model.names)}")
    print(f"So mon trong CSV: {len(nutrition_data)}")

    for class_id, food_name in model.names.items():
        normalized_name = food_name.strip().lower()

        if normalized_name in nutrition_data:
            matched.append((class_id, food_name))
            status = "OK"
        else:
            missing.append((class_id, food_name))
            status = "MISSING"

        print(f"[{status}] {class_id:02d}: {food_name}")

    print("\n=== TONG KET ===")
    print(f"So mon khop: {len(matched)}")
    print(f"So mon thieu: {len(missing)}")

    if missing:
        print("\nCAC MON CAN BO SUNG:")
        for class_id, food_name in missing:
            print(f"{class_id:02d}: {food_name}")
    else:
        print(f"\nTAT CA {len(model.names)} LOP DEU CO DU LIEU DINH DUONG!")

    return len(missing)


if __name__ == "__main__":
    raise SystemExit(1 if main() else 0)
