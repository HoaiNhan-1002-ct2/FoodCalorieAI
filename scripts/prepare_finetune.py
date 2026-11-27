from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

LABEL_DIR = PROJECT_ROOT / "dataset" / "finetune" / "train" / "labels"

CLASS_MAPPING = {
    0: 16,  # egg sunny-side up
    1: 19,  # french fries
    2: 14,  # fried chicken
    3: 4,   # fried rice
    4: 17,  # green salad
    5: 7,   # pizza
    6: 3,   # sushi
}


def main():
    if not LABEL_DIR.exists():
        raise FileNotFoundError(f"Label directory not found: {LABEL_DIR}")

    label_files = list(LABEL_DIR.glob("*.txt"))

    print("=" * 60)
    print("FOODCALORIEAI - REMAP FINETUNE LABELS")
    print("=" * 60)
    print(f"Label directory : {LABEL_DIR}")
    print(f"Label files     : {len(label_files)}")
    print()

    for label_file in label_files:
        lines = label_file.read_text(encoding="utf-8").splitlines()

        new_lines = []

        for line in lines:
            if not line.strip():
                continue

            parts = line.split()

            old_class_id = int(parts[0])

            if old_class_id not in CLASS_MAPPING:
                raise ValueError(
                    f"Unknown class ID {old_class_id} in {label_file.name}"
                )

            new_class_id = CLASS_MAPPING[old_class_id]

            parts[0] = str(new_class_id)

            new_lines.append(" ".join(parts))

        label_file.write_text(
            "\n".join(new_lines) + ("\n" if new_lines else ""),
            encoding="utf-8"
        )

        print(f"[OK] {label_file.name}")

    print()
    print("Remap completed.")


if __name__ == "__main__":
    main()