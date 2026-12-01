import { useState } from "react";
import { getVietnameseFoodName } from "../utils/foodNames";
import { formatNumber } from "../utils/formatters";

function FoodDetection({ preview, foods, loading }) {
  const [loadedImage, setImageSize] = useState(null);

  const imageSize =
    loadedImage?.preview === preview ? loadedImage : null;

  function handleImageLoad(event) {
    const image = event.currentTarget;

    setImageSize({
      preview,
      width: image.naturalWidth,
      height: image.naturalHeight,
    });
  }

  return (
    <div className="image-result-wrapper">
      <img
        key={preview}
        src={preview}
        alt="Ảnh món ăn"
        className="preview-image"
        onLoad={handleImageLoad}
      />

      {loading && <div className="am-scan" aria-hidden="true"/>}
      {imageSize &&
        imageSize.width > 0 &&
        imageSize.height > 0 &&
        foods?.length > 0 && (
          <svg
            className="detection-overlay"
            viewBox={`0 0 ${imageSize.width} ${imageSize.height}`}
            preserveAspectRatio="xMidYMid meet"
            aria-label="Khung nhận diện món ăn bằng YOLO"
          >
            {foods.map((food, index) => {
              if (!food.bbox) return null;

              const { x1, y1, x2, y2 } = food.bbox;
              const boxWidth = x2 - x1;
              const boxHeight = y2 - y1;

              if (
                ![x1, y1, x2, y2].every(Number.isFinite) ||
                boxWidth <= 0 ||
                boxHeight <= 0
              ) {
                return null;
              }

              const name = getVietnameseFoodName(food.name);
              const confidence = formatNumber(
                food.confidence * 100
              );
              const label = `${name} · ${confidence}%`;

              const fontSize = Math.max(
                11,
                imageSize.width * 0.025
              );

              const labelWidth = Math.min(
                imageSize.width,
                label.length * fontSize * 0.57 + 16
              );

              const labelHeight = fontSize + 12;

              const labelX = Math.max(
                0,
                Math.min(x1, imageSize.width - labelWidth)
              );

              const labelY =
                y1 >= labelHeight
                  ? y1 - labelHeight
                  : Math.min(
                      y2,
                      imageSize.height - labelHeight
                    );

              return (
                <g key={index}>
                  <rect
                    x={x1}
                    y={y1}
                    width={boxWidth}
                    height={boxHeight}
                    fill="none"
                    stroke="#22c55e"
                    strokeWidth={Math.max(
                      2,
                      imageSize.width * 0.005
                    )}
                    vectorEffect="non-scaling-stroke"
                  />

                  <rect
                    x={labelX}
                    y={labelY}
                    width={labelWidth}
                    height={labelHeight}
                    rx="4"
                    fill="#15803d"
                  />

                  <text
                    x={labelX + 8}
                    y={
                      labelY +
                      labelHeight / 2 +
                      fontSize * 0.35
                    }
                    fill="#ffffff"
                    fontSize={fontSize}
                    fontWeight="600"
                  >
                    {label}
                  </text>
                </g>
              );
            })}
          </svg>
        )}
    </div>
  );
}

export default FoodDetection;
