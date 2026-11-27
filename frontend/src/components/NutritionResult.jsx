
import { useEffect, useState } from "react";

import { getVietnameseFoodName } from "../utils/foodNames";
import { formatNumber } from "../utils/formatters";
import {
  calculateMultipleNutrition,
  updateAnalysisPortions,
} from "../services/api";
import { useNotification } from "./NotificationProvider";

function NutritionResult({ result }) {
  const { notify } = useNotification();

  const [grams, setGrams] = useState([]);
  const [calculatedResult, setCalculatedResult] = useState(null);
  const [calculating, setCalculating] = useState(false);
  const [error, setError] = useState("");
  const [savedGrams, setSavedGrams] = useState([]);

  useEffect(() => {
    setCalculatedResult(null);
    setError("");

    const initialGrams = result?.foods?.map((food) =>
      food.estimated_grams == null
        ? ""
        : String(food.estimated_grams)
    ) || [];

    setGrams(initialGrams);
    setSavedGrams(initialGrams);
  }, [result]);

  const displayResult = calculatedResult || result;
  const hasUnsavedChanges = grams.some(
    (value, index) => {
      const savedValue = savedGrams[index];

      if (value === "" || savedValue === "") {
        return value !== savedValue;
      }

      return Number(value) !== Number(savedValue);
    }
  );

  function handleGramChange(index, value) {
    setGrams((current) =>
      current.map((item, i) =>
        i === index ? value : item
      )
    );

    setError("");
  }

  async function handleRecalculate() {
    if (!result?.foods?.length || calculating) return;

    const foods = result.foods.map((food, index) => ({
      name: food.name,
      grams: Number(grams[index]),
    }));

    const invalid = foods.some(
      (food, index) =>
        String(grams[index] ?? "").trim() === "" ||
        !Number.isFinite(food.grams) ||
        food.grams <= 0 ||
        food.grams > 100000
    );

    if (invalid) {
      const message =
        "Vui lòng nhập khối lượng hợp lệ cho tất cả món ăn.";

      setError(message);
      notify(message, "error");
      return;
    }

    setCalculating(true);
    setError("");

    try {

      let data;

      if (result.analysis_id && result.saved_to_history) {
        const updated = await updateAnalysisPortions(
          result.analysis_id,
          result.foods.map((food, index) => ({
            food_id: food.food_id,
            grams: Number(grams[index]),
          }))
        );

        data = {
          ...updated,
          foods: updated.foods.map((food) => ({
            food_id: food.id,
            name: food.food_name,
            estimated_grams: food.estimated_grams,
            nutrition: {
              calories: food.calories,
              protein: food.protein,
              carbs: food.carbs,
              fat: food.fat,
            },
          })),
        };
      } else {
        data = await calculateMultipleNutrition(foods);
      }

      const mergedFoods = result.foods.map((food, index) => {
        const updatedFood = result.analysis_id
          ? data.foods.find(
              (item) =>
                item.food_id === food.food_id
            ) || data.foods[index]
          : data.foods[index];

        return {
          ...food,
          estimated_grams: updatedFood.estimated_grams,
          nutrition: updatedFood.nutrition,
        };
      });

      setCalculatedResult({
        ...result,
        ...data,
        foods: mergedFoods,
      });

      setSavedGrams(
        mergedFoods.map((food) =>
          String(food.estimated_grams)
        )
      );

      notify(
        result.saved_to_history
          ? "Đã tính lại và lưu kết quả vào lịch sử."
          : "Đã tính lại dinh dưỡng thành công.",
        "success"
      );
    } catch (err) {
      const message =
        err instanceof Error
          ? err.message
          : "Không thể tính lại dinh dưỡng.";

      setError(message);
      notify(message, "error");
    } finally {
      setCalculating(false);
    }
  }

  const nutritionStatus = displayResult?.nutrition_status;
  const foods = displayResult?.foods || [];


  return (
    <section className="panel results-panel">
      <div className="panel-heading">
        <span className="analysis-eyebrow">
          AI NUTRITION REPORT
        </span>
        <h2>Kết quả phân tích</h2>
        <p>Thông tin món ăn và giá trị dinh dưỡng ước tính</p>
      </div>

      {!result ? (
        <div className="empty-state">
          <div className="empty-icon">◈</div>
          <h3>Chưa có kết quả</h3>
          <p>
            Chọn ảnh món ăn và bắt đầu phân tích để xem
            thông tin dinh dưỡng tại đây.
          </p>
        </div>
      ) : (
        <div className="results-content">
          <div className="weight-card">
            <span>
              {calculatedResult
                ? "Tổng khối lượng sau điều chỉnh"
                : "Tổng khối lượng ước tính"}
            </span>

            <strong>
              {formatNumber(
                displayResult.total_estimated_grams
              )}{" "}
              g
            </strong>

            <small>
              {foods.length === 0
                ? "Không có khối lượng để ước lượng"
                : calculatedResult
                  ? "Đã cập nhật theo khối lượng bạn nhập"
                  : result.weight_source === "ai"
                    ? "Ước lượng bằng EfficientNet-B0"
                    : result.weight_source === "manual"
                      ? "Khối lượng nhập thủ công"
                      : "Chưa có thông tin khối lượng"}
            </small>
          </div>

          <div className="nutrition-section-header">
            <h3>Thực phẩm nhận diện</h3>
            <span className="nutrition-count">
              {foods.length} món
            </span>
          </div>

          {foods.length > 0 ? (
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

                    {Number.isFinite(
                      Number(food.confidence)
                    ) &&
                      food.confidence != null && (
                        <span>
                          Độ tin cậy:{" "}
                          {formatNumber(
                            Number(food.confidence) * 100
                          )}
                          %
                        </span>
                      )}

                    {food.nutrition && (
                      <span className="nutrition-food-calories">
                        {formatNumber(
                          food.nutrition.calories
                        )}{" "}
                        kcal
                      </span>
                    )}
                  </div>

                  <div className="food-portion-input">
                    <label htmlFor={`food-grams-${index}`}>
                      Khối lượng (g)
                    </label>
                    <input
                      id={`food-grams-${index}`}
                      type="number"
                      min="0.01"
                      max="100000"
                      step="any"
                      placeholder="Nhập gram"
                      value={grams[index] ?? ""}
                      disabled={calculating}
                      onChange={(event) =>
                        handleGramChange(
                          index,
                          event.target.value
                        )
                      }
                    />
                  </div>
                </div>
              ))}
            </div>
          ) : null}

          {foods.length > 0 && (
            <div className="portion-actions">
              {hasUnsavedChanges && (
                <p
                  className="portion-unsaved-warning"
                  role="status"
                >
                  Có thay đổi khối lượng chưa lưu.
                  Các giá trị dinh dưỡng bên dưới vẫn
                  là kết quả đã tính gần nhất.
                </p>
              )}

              <p>
                Bạn có thể chỉnh sửa khối lượng từng món
                và tính lại giá trị dinh dưỡng.
              </p>

              <button
                type="button"
                className="analyze-button"
                disabled={
                  calculating || !hasUnsavedChanges
                }
                onClick={handleRecalculate}
              >
                {calculating
                  ? "Đang tính toán..."
                  : result.saved_to_history
                    ? "Tính lại và lưu kết quả"
                    : "Tính lại dinh dưỡng"}
              </button>
            </div>
          )}

          {error && (
            <p className="error-message" role="alert">
              {error}
            </p>
          )}

          {nutritionStatus === "calculated" ? (
            <div className="nutrition-summary">
              <div className="nutrition-section-header">
                <h3>Tổng giá trị dinh dưỡng</h3>
              </div>

              <div className="nutrition-grid">
                <div className="nutrition-card calories">
                  <span>Năng lượng</span>
                  <strong>
                    {formatNumber(
                      displayResult.total_calories
                    )}
                  </strong>
                  <small>kcal</small>
                </div>

                <div className="nutrition-card">
                  <span>Protein</span>
                  <strong>
                    {formatNumber(
                      displayResult.total_protein
                    )}
                  </strong>
                  <small>g</small>
                </div>

                <div className="nutrition-card">
                  <span>Carbs</span>
                  <strong>
                    {formatNumber(
                      displayResult.total_carbs
                    )}
                  </strong>
                  <small>g</small>
                </div>

                <div className="nutrition-card">
                  <span>Chất béo</span>
                  <strong>
                    {formatNumber(
                      displayResult.total_fat
                    )}
                  </strong>
                  <small>g</small>
                </div>
              </div>

              {calculatedResult && (
                <p
                  className={
                    result.saved_to_history
                      ? "portion-saved-success"
                      : "info-message"
                  }
                  role="status"
                >
                  {result.saved_to_history
                    ? "Kết quả đã được tính lại và lưu vào lịch sử MySQL."
                    : "Kết quả đã được tính lại nhưng chưa lưu vào lịch sử."}
                </p>
              )}
            </div>
          ) : (
            <p className="info-message">
              {nutritionStatus ===
              "multiple_foods_need_portions"
                ? "Ảnh có nhiều món. Hãy nhập gram từng món rồi nhấn Tính lại dinh dưỡng."
                : nutritionStatus ===
                    "nutrition_unavailable"
                  ? "Chưa có dữ liệu dinh dưỡng phù hợp."
                  : nutritionStatus ===
                      "no_food_detected"
                    ? "Không phát hiện được món ăn."
                    : "Chưa đủ thông tin để tính dinh dưỡng."}
            </p>
          )}
        </div>
      )}
    </section>
  );
}

export default NutritionResult;
