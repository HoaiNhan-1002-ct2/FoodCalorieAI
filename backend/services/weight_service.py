import torch
import torch.nn as nn
from PIL import Image
from torchvision import transforms
from torchvision.models import efficientnet_b0
from backend.core.config import WEIGHT_MODEL_PATH

MODEL_PATH = WEIGHT_MODEL_PATH

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


class WeightEstimationService:
    def __init__(self):
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"Không tìm thấy mô hình: {MODEL_PATH}"
            )

        # Khởi tạo đúng kiến trúc đã train trên Kaggle
        self.model = efficientnet_b0(weights=None)

        in_features = self.model.classifier[1].in_features

        self.model.classifier = nn.Sequential(
            nn.Dropout(p=0.3),
            nn.Linear(in_features, 128),
            nn.ReLU(),
            nn.Dropout(p=0.2),
            nn.Linear(128, 1)
        )

        # Nạp checkpoint V2
        checkpoint = torch.load(
            MODEL_PATH,
            map_location=DEVICE,
            weights_only=True
        )

        self.model.load_state_dict(
            checkpoint["model_state_dict"]
        )

        self.model.to(DEVICE)
        self.model.eval()

        self.target_scale = checkpoint.get(
            "target_scale", 100.0
        )

        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])

        print("Đã tải EfficientNet-B0 Weight V2")
        print("Device:", DEVICE)
        print(
            "Best Validation MAE:",
            checkpoint.get("best_val_mae_g"),
            "g"
        )

    @torch.inference_mode()
    def predict(self, image: Image.Image) -> float:
        """
        Dự đoán tổng khối lượng thức ăn (gram)
        từ một ảnh RGB.
        """
        image = image.convert("RGB")

        tensor = (
            self.transform(image)
            .unsqueeze(0)
            .to(DEVICE)
        )

        output = self.model(tensor)

        grams = (
            output.squeeze().item()
            * self.target_scale
        )

        # Không trả về khối lượng âm
        return round(max(0.0, grams), 2)


# Khởi tạo một lần, dùng lại cho các request
weight_service = WeightEstimationService()
