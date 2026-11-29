import { getVietnameseFoodName } from "../utils/foodNames";
import { formatNumber } from "../utils/formatters";

function NutritionResult({ result }) {
  const foods = result?.foods || [];
  const nutritionStatus = result?.nutrition_status;

  const nutrients = [
    { label: "Năng lượng", key: "calories", unit: "kcal" },
    { label: "Protein", key: "protein", unit: "g" },
    { label: "Carbs", key: "carbs", unit: "g" },
    { label: "Chất béo", key: "fat", unit: "g" },
  ];

  function displayValue(value) {
    if (value == null || !Number.isFinite(Number(value))) {
      return "—";
    }

    return formatNumber(Number(value));
  }

  return (
    <section className="panel results-panel">
      <div className="panel-heading">
        <span className="analysis-eyebrow">
          AI NUTRITION REPORT
        </span>

        <h2>Kết quả phân tích</h2>

        <p>
          Khối lượng và giá trị dinh dưỡng được
          ước lượng tự động bằng AI.
        </p>
      </div>

      {!result ? (
        <div className="empty-state">
          <div className="empty-icon">◈</div>
          <h3>Chưa có kết quả</h3>

          <p>
            Chọn ảnh món ăn và bắt đầu phân tích
            để xem thông tin dinh dưỡng tại đây.
          </p>
        </div>
      ) : (
        <div className="results-content">
          <div className="weight-card">
            <span>Tổng khối lượng ước tính</span>

            <strong>
              {result.total_estimated_grams == null
                ? "—"
                : `${displayValue(
                    result.total_estimated_grams
                  )} g`}
            </strong>

            <small>
              {foods.length === 0
                ? "Không có khối lượng để ước lượng"
                : result.weight_source === "ai"
                  ? "Ước lượng bằng EfficientNet-B0"
                  : "Chưa xác định nguồn khối lượng"}
            </small>
          </div>

          <div className="nutrition-section-header">
            <h3>Thực phẩm nhận diện</h3>

            <span className="nutrition-count">
              {foods.length} món
            </span>
          </div>

          {foods.length > 0 && (
            <div className="nutrition-food-list">
              {foods.map((food, index) => (
                <div
                  className="food-item nutrition-food-card"
                  key={food.food_id ?? index}
                >
                  <div className="food-info">
                    <div className="nutrition-food-heading">
                      <span className="nutrition-food-number">
                        {index + 1}
                      </span>

                      <strong>
                        {getVietnameseFoodName(food.name)}
                      </strong>
                    </div>

                    {getVietnameseFoodName(food.name) !==
                      food.name && (
                      <span>Tên gốc: {food.name}</span>
                    )}

                    {food.confidence != null &&
                      Number.isFinite(
                        Number(food.confidence)
                      ) && (
                        <span>
                          Độ tin cậy nhận diện:{" "}
                          {displayValue(
                            Number(food.confidence) * 100
                          )}
                          %
                        </span>
                      )}

                    <span>
                      Khối lượng ước tính:{" "}
                      <strong>
                        {displayValue(food.estimated_grams)} g
                      </strong>
                    </span>

                    {food.nutrition ? (
                      <>
                        <span className="nutrition-food-calories">
                          {displayValue(
                            food.nutrition.calories
                          )} kcal
                        </span>

                        <span>
                          Protein:{" "}
                          {displayValue(
                            food.nutrition.protein
                          )} g
                        </span>

                        <span>
                          Carbs:{" "}
                          {displayValue(
                            food.nutrition.carbs
                          )} g
                        </span>

                        <span>
                          Chất béo:{" "}
                          {displayValue(
                            food.nutrition.fat
                          )} g
                        </span>
                      </>
                    ) : (
                      <span>
                        Chưa có dữ liệu dinh dưỡng phù hợp.
                      </span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}

          {nutritionStatus === "calculated" ||
          nutritionStatus === "no_food_detected" ? (
            <div className="nutrition-summary">
              <div className="nutrition-section-header">
                <h3>Tổng giá trị dinh dưỡng</h3>
              </div>

              <div className="nutrition-grid">
                {nutrients.map((item) => (
                  <div
                    key={item.key}
                    className={
                      item.key === "calories"
                        ? "nutrition-card calories"
                        : "nutrition-card"
                    }
                  >
                    <span>{item.label}</span>

                    <strong>
                      {displayValue(
                        result[`total_${item.key}`]
                      )}
                    </strong>

                    <small>{item.unit}</small>
                  </div>
                ))}
              </div>
            </div>
          ) : null}

          {nutritionStatus === "no_food_detected" ? (
            <p className="info-message">
              Không phát hiện được món ăn.
              Vui lòng thử ảnh khác.
            </p>
          ) : nutritionStatus === "nutrition_unavailable" ? (
            <p className="info-message">
              Một hoặc nhiều món chưa có dữ liệu
              dinh dưỡng phù hợp.
            </p>
          ) : nutritionStatus !== "calculated" ? (
            <p className="info-message">
              Chưa đủ thông tin để tính dinh dưỡng.
            </p>
          ) : null}

          {foods.length > 0 && (
            <p className="info-message">
              Khối lượng và giá trị dinh dưỡng được
              ước lượng tự động. Kết quả mang tính
              tham khảo và có thể khác với thực tế.
            </p>
          )}

          {result.saved_to_history && (
            <p
              className="portion-saved-success"
              role="status"
            >
              Kết quả phân tích đã được lưu vào lịch sử.
            </p>
          )}
        </div>
      )}
    </section>
  );
}

export default NutritionResult;
