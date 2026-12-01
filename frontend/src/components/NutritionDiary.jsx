import "./NutritionDiary.css";
import "./DiaryModern.css";
import { BookOpen, ChevronLeft, ChevronRight, Flame, Beef, Wheat, Droplet, Sunrise, Sun, Moon, Apple, Plus, Utensils, Pencil, Trash2 } from "lucide-react";
import { useEffect, useRef, useState } from "react";

import {
  createNutritionDiaryEntry,
  getNutritionDiary,
  getNutritionDiarySummary,
  updateNutritionDiaryEntry,
  deleteNutritionDiaryEntry,
  searchFoodNames,
  getNutritionGoalProgress,
} from "../services/api";

import { useNotification } from "./useNotification";


const MEAL_LABELS = {
  breakfast: "Bữa sáng",
  lunch: "Bữa trưa",
  dinner: "Bữa tối",
  snack: "Ăn nhẹ",
};


function getTodayLocal() {
  const now = new Date();

  const year = now.getFullYear();
  const month = String(now.getMonth() + 1).padStart(2, "0");
  const day = String(now.getDate()).padStart(2, "0");

  return `${year}-${month}-${day}`;
}


function formatNumber(value) {
  return Number(value || 0).toLocaleString("vi-VN", {
    maximumFractionDigits: 2,
  });
}

function getDiaryDateLabel(selectedDate) {
  const today = new Intl.DateTimeFormat("en-CA", {
    timeZone: "Asia/Ho_Chi_Minh",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).format(new Date());

  const yesterday = new Date(today + "T12:00:00Z");
  yesterday.setUTCDate(yesterday.getUTCDate() - 1);

  const tomorrow = new Date(today + "T12:00:00Z");
  tomorrow.setUTCDate(tomorrow.getUTCDate() + 1);

  if (selectedDate === today) {
    return "Hôm nay";
  }

  if (selectedDate === yesterday.toISOString().slice(0, 10)) {
    return "Hôm qua";
  }

  if (selectedDate === tomorrow.toISOString().slice(0, 10)) {
    return "Ngày mai";
  }

  return selectedDate.split("-").reverse().join("/");
}

function NutritionDiary() {
  const [selectedDate, setSelectedDate] = useState(
    getTodayLocal
  );

  const [goalResult, setGoalData] = useState(null);
  const [entries, setEntries] = useState([]);
  const [summary, setSummary] = useState(null);
  const [mealTypes, setMealTypes] = useState(null);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [showAddForm, setShowAddForm] = useState(false);
  const [editingEntryId, setEditingEntryId] = useState(null);
  const [mealDate, setMealDate] = useState(selectedDate);
  const [savingMeal, setSavingMeal] = useState(false);
  const [formError, setFormError] = useState("");
  const [refreshKey, setRefreshKey] = useState(0);

  const goalData =
    goalResult?.date === selectedDate &&
    goalResult?.version === refreshKey
      ? goalResult.data
      : null;

  useEffect(() => {
    let cancelled = false;
    getNutritionGoalProgress(selectedDate).then(data => {
      if (!cancelled) setGoalData({
        date: selectedDate,
        version: refreshKey,
        data
      });
    }).catch(() => {});
    return () => { cancelled = true; };
  }, [selectedDate, refreshKey]);

  const [deletingEntryId, setDeletingEntryId] = useState(null)

  const { notify, confirm } = useNotification();

  const [mealType, setMealType] = useState("breakfast");
  const [mealNotes, setMealNotes] = useState("");

  const [mealFoods, setMealFoods] = useState([
    { food_name: "", grams: "" },
  ]);

  const [foodSuggestions, setFoodSuggestions] = useState([]);
  const [activeFoodIndex, setActiveFoodIndex] = useState(null);
  const [searchingFoods, setSearchingFoods] = useState(false);
  const [foodNameMap, setFoodNameMap] = useState({});
  const foodSearchTimerRef = useRef(null);
  const foodSearchIdRef = useRef(0);

  useEffect(() => {
    return () => {
      // Hủy bộ hẹn giờ khi rời trang
      if (foodSearchTimerRef.current !== null) {
        clearTimeout(foodSearchTimerRef.current);
        foodSearchTimerRef.current = null;
      }

      // Vô hiệu hóa kết quả tìm kiếm đang chờ
      ++foodSearchIdRef.current;
    };
  }, []);

  useEffect(() => {
    let cancelled = false;

    async function loadFoodNames() {
      try {
        const data = await searchFoodNames("");

        if (cancelled) return;

        const mapping = {};

        (data.foods || []).forEach((food) => {
          mapping[food.food_name] = food.vietnamese_name;
        });

        setFoodNameMap(mapping);
      } catch (error) {
        if (!cancelled) {
          console.error(
            "Không thể tải tên món ăn tiếng Việt:",
            error
          );
        }
      }
    }

    loadFoodNames();

    return () => {
      cancelled = true;
    };
  }, []);

  function handleSearchFood(index, value) {
    updateFoodRow(index, "food_name", value);
    setActiveFoodIndex(index);
    setFoodSuggestions([]);

    if (foodSearchTimerRef.current !== null) {
      clearTimeout(foodSearchTimerRef.current);
      foodSearchTimerRef.current = null;
    }

    const searchId = ++foodSearchIdRef.current;

    if (!value.trim()) {
      setSearchingFoods(false);
      setActiveFoodIndex(null);
      return;
    }

    setSearchingFoods(true);

    foodSearchTimerRef.current = setTimeout(async () => {
      foodSearchTimerRef.current = null;

      try {
        const data = await searchFoodNames(value);

        if (searchId !== foodSearchIdRef.current) {
          return;
        }

        setFoodSuggestions(data.foods || []);
      } catch (error) {
        if (searchId !== foodSearchIdRef.current) {
          return;
        }

        console.error("Lỗi tìm kiếm món ăn:", error);
        setFoodSuggestions([]);
      } finally {
        if (searchId === foodSearchIdRef.current) {
          setSearchingFoods(false);
        }
      }
    }, 300);
  }

  function handleSelectFood(index, food) {
    if (foodSearchTimerRef.current !== null) {
      clearTimeout(foodSearchTimerRef.current);
      foodSearchTimerRef.current = null;
    }

    ++foodSearchIdRef.current;

    updateFoodRow(index, "food_name", food.food_name);

    setFoodSuggestions([]);
    setSearchingFoods(false);
    setActiveFoodIndex(null);
  }

  function addFoodRow() {
    if (mealFoods.length >= 50) return;

    setMealFoods((current) => [
      ...current,
      { food_name: "", grams: "" },
    ]);
  }

  function updateFoodRow(index, field, value) {
    setMealFoods((current) =>
      current.map((food, i) =>
        i === index
          ? { ...food, [field]: value }
          : food
      )
    );
  }

  function removeFoodRow(index) {
    if (mealFoods.length <= 1) return;

    // Hủy bộ hẹn giờ tìm kiếm đang chờ
    if (foodSearchTimerRef.current !== null) {
      clearTimeout(foodSearchTimerRef.current);
      foodSearchTimerRef.current = null;
    }

    // Vô hiệu hóa kết quả tìm kiếm cũ
    ++foodSearchIdRef.current;

    // Đóng danh sách gợi ý
    setFoodSuggestions([]);
    setActiveFoodIndex(null);
    setSearchingFoods(false);

    // Xóa dòng món ăn được chọn
    setMealFoods((current) =>
      current.filter((_, i) => i !== index)
    );
  }

  function closeAddForm() {
    // Hủy bộ hẹn giờ tìm kiếm đang chờ
    if (foodSearchTimerRef.current !== null) {
      clearTimeout(foodSearchTimerRef.current);
      foodSearchTimerRef.current = null;
    }

    // Vô hiệu hóa kết quả từ các yêu cầu cũ
    ++foodSearchIdRef.current;

    // Đóng và xóa danh sách gợi ý
    setFoodSuggestions([]);
    setActiveFoodIndex(null);
    setSearchingFoods(false);

    // Khôi phục trạng thái form
    setShowAddForm(false);
    setMealDate(selectedDate);
    setMealType("breakfast");
    setMealNotes("");
    setMealFoods([{ food_name: "", grams: "" }]);
    setFormError("");
    setEditingEntryId(null);
  }

  function openEditForm(entry) {

    // Hủy bộ hẹn giờ tìm kiếm đang chờ
    if (foodSearchTimerRef.current !== null) {
      clearTimeout(foodSearchTimerRef.current);
      foodSearchTimerRef.current = null;
    }

    // Vô hiệu hóa các kết quả tìm kiếm cũ
    ++foodSearchIdRef.current;

    // Đặt lại danh sách gợi ý
    setFoodSuggestions([]);
    setActiveFoodIndex(null);
    setSearchingFoods(false);

    setEditingEntryId(entry.id);

    setMealDate(entry.meal_date);
    setMealType(entry.meal_type);
    setMealNotes(entry.notes || "");

    setMealFoods(
      entry.foods.map((food) => ({
        food_name: food.food_name,
        grams: String(food.grams),
      }))
    );

    setFormError("");
    setShowAddForm(true);
  }

  async function handleSaveMeal() {
    if (savingMeal) return;

    setFormError("");

    if (!mealDate) {
      setFormError("Vui lòng chọn ngày ăn.");
      return;
    }

    if (mealFoods.length === 0) {
      setFormError("Vui lòng thêm ít nhất một món ăn.");
      return;
    }

    const foods = [];

    for (let index = 0; index < mealFoods.length; index++) {
      const food = mealFoods[index];
      const foodName = food.food_name.trim();
      const gramsText = String(food.grams).trim();
      const grams = Number(gramsText);

      if (!foodName) {
        setFormError(
          `Vui lòng nhập tên món ăn ${index + 1}.`
        );
        return;
      }

      if (
        !gramsText ||
        !Number.isFinite(grams) ||
        grams <= 0 ||
        grams > 100000
      ) {
        setFormError(
          `Khối lượng món ăn ${index + 1} phải lớn hơn 0 và không vượt quá 100000 g.`
        );
        return;
      }

      foods.push({
        food_name: foodName,
        grams,
      });
    }

    const payload = {
      meal_date: mealDate,
      meal_type: mealType,
      notes: mealNotes.trim() || null,
      foods,
    };

    setSavingMeal(true);

    try {
      const isEditing = editingEntryId !== null;

      if (isEditing) {
        await updateNutritionDiaryEntry(
          editingEntryId,
          payload
        );
      } else {
        await createNutritionDiaryEntry(payload);
      }

      notify(
        isEditing
          ? "Đã cập nhật bữa ăn thành công!"
          : "Đã thêm bữa ăn vào nhật ký!",
        "success"
      );

      const savedDate = mealDate;

      closeAddForm();

      if (savedDate !== selectedDate) {
        setSelectedDate(savedDate);
      } else {
        setRefreshKey((current) => current + 1);
      }
    } catch (err) {
      const message =
        err instanceof Error
          ? err.message
          : "Không thể lưu bữa ăn.";

      setFormError(message);
    } finally {
      setSavingMeal(false);
    }
  }

  async function handleDeleteMeal(entry) {
    if (deletingEntryId !== null) return;

    const mealName =
      MEAL_LABELS[entry.meal_type] ||
      "bữa ăn này";

    const confirmed = await confirm({
      title: "Xóa bữa ăn",
      message:
        `Bạn có chắc chắn muốn xóa ${mealName}? ` +
        "Dữ liệu món ăn và dinh dưỡng của bữa này " +
        "sẽ bị xóa khỏi nhật ký.",
      confirmText: "Xóa bữa ăn",
      cancelText: "Hủy",
      danger: true,
    });

    if (!confirmed) return;

    setDeletingEntryId(entry.id);

    try {
      await deleteNutritionDiaryEntry(entry.id);

      notify("Đã xóa bữa ăn thành công!", "success");

      setRefreshKey((current) => current + 1);
    } catch (err) {
      const message =
        err instanceof Error
          ? err.message
          : "Không thể xóa bữa ăn.";

      notify(message, "error");
    } finally {
      setDeletingEntryId(null);
    }
  }

  useEffect(() => {
    let cancelled = false;

    async function loadDiary() {
      setLoading(true);
      setError("");

      try {
        const [diaryData, summaryData] = await Promise.all([
          getNutritionDiary(selectedDate),
          getNutritionDiarySummary(selectedDate),
        ]);

        if (cancelled) return;

        setEntries(diaryData.entries || []);
        setSummary(summaryData.summary || null);
        setMealTypes(summaryData.meal_types || null);

      } catch (err) {
        if (cancelled) return;

        const message =
          err instanceof Error
            ? err.message
            : "Không thể tải nhật ký dinh dưỡng.";

        setError(message);
        setEntries([]);
        setSummary(null);
        setMealTypes(null);

        notify(message, "error");

      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    loadDiary();

    return () => {
      cancelled = true;
    };
  }, [selectedDate, refreshKey, notify]);

  function shiftDate(offset) {
    const date = new Date(selectedDate + "T12:00:00");
    date.setDate(date.getDate() + offset);
    setSelectedDate(`${date.getFullYear()}-${String(date.getMonth()+1).padStart(2,"0")}-${String(date.getDate()).padStart(2,"0")}`);
  }
  const mealIcons = { breakfast: Sunrise, lunch: Sun, dinner: Moon, snack: Apple };
  const metrics = [ ["Năng lượng", "calories", "kcal", Flame], ["Protein", "protein", "g", Beef], ["Carbs", "carbs", "g", Wheat], ["Chất béo", "fat", "g", Droplet] ];
  return (
    <section className="nutrition-diary-page dm-page">

      <div className="nutrition-diary-header">
        <div>
          <span className="dm-kicker"><BookOpen size={18}/> NHẬT KÝ CÁ NHÂN</span><h1>Nhật ký dinh dưỡng</h1>
          <p>
            Theo dõi các bữa ăn và lượng dinh dưỡng
            bạn đã tiêu thụ mỗi ngày.
          </p>
        </div>

        <div className="nutrition-diary-date">
          <button type="button" onClick={() => shiftDate(-1)} aria-label="Ngày trước"><ChevronLeft size={20}/></button>
          <label htmlFor="diary-date">
            Chọn ngày
          </label>

          <input
            id="diary-date"
            type="date"
            value={selectedDate}
            onChange={(event) =>
              event.target.value && setSelectedDate(event.target.value)
            }
          />
          <button type="button" onClick={() => shiftDate(1)} aria-label="Ngày sau"><ChevronRight size={20}/></button>
          <button
            type="button"
            onClick={() => setSelectedDate(getTodayLocal())}
            title="Quay về ngày hôm nay"
            aria-label="Quay về ngày hôm nay"
          >
            {getDiaryDateLabel(selectedDate)}
          </button>
        </div>
      </div>

      {loading && (
        <div className="nutrition-diary-state" role="status">
          Đang tải nhật ký dinh dưỡng...
        </div>
      )}

      {!loading && error && (
        <div className="nutrition-diary-state diary-error" role="alert">
          {error}
        </div>
      )}

      {!loading && !error && (
        <>
          <div className="dm-dashboard">
            {metrics.map(([label,key,unit,Icon],index) => {
              const value = Number(summary?.[`total_${key}`] || 0);
              const target = Number(goalData?.goal?.[`daily_${key}`]);
              const valid = Number.isFinite(target) && target > 0;
              const percent = valid ? Math.max(0, Math.min(100, value / target * 100)) : 0;
              return <article className={`dm-metric dm-metric-${index}`} key={key}>
                <span className="dm-metric-label"><Icon size={21}/> {label}</span>
                {index === 0 && <svg className="dm-ring" viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="49" fill="none" stroke="#e2eee7" strokeWidth="10"/><circle cx="60" cy="60" r="49" fill="none" stroke="currentColor" strokeWidth="10" pathLength="100" strokeDasharray={`${percent} 100`} strokeLinecap="round" transform="rotate(-90 60 60)"/><text x="60" y="65" textAnchor="middle" fill="currentColor" fontSize="18" fontWeight="700">{valid ? `${Math.round(value/target*100)}%` : "—"}</text></svg>}
                <strong>{formatNumber(value)} <small>{unit}</small></strong>
                <span>{valid ? `${goalData.goal.is_configured ? "Mục tiêu" : "Mục tiêu mặc định"}: ${formatNumber(target)} ${unit}` : "Chưa tải được mục tiêu"}</span>
                {index !== 0 && <div className="dm-track"><div style={{width: `${percent}%`}}/></div>}
              </article>;
            })}
          </div>

          <div className="nutrition-diary-meal-overview">
            {Object.entries(MEAL_LABELS).map(
              ([type, label]) => (
                <div
                  className="diary-meal-overview-card"
                  key={type}
                >
                  <span className="dm-meal-label">{(() => { const Icon = mealIcons[type]; return <Icon size={24}/>; })()}{label}</span>

                  <strong>
                    {formatNumber(
                      mealTypes?.[type]?.total_calories
                    )} kcal
                  </strong>

                  <small>
                    {mealTypes?.[type]?.total_entries || 0}
                    {" bữa ăn"}
                  </small>
                </div>
              )
            )}
          </div>

          <div className="nutrition-diary-list-header">
            <h2>Danh sách bữa ăn</h2>

            <div className="diary-list-actions">
              <span className="diary-entry-count">
                {summary?.total_entries || 0} bữa ăn
              </span>

              <button
                type="button"
                className="diary-add-button"
                onClick={() => {
                  setEditingEntryId(null);
                  setMealDate(selectedDate);
                  setMealType("breakfast");
                  setMealNotes("");
                  setMealFoods([{ food_name: "", grams: "" }]);
                  setFormError("");
                  setShowAddForm(true);
                }}
              >
                <Plus size={18}/> Thêm bữa ăn
              </button>
            </div>
          </div>

          {showAddForm && (
            <div className="diary-form-backdrop">
              <div
                className="diary-form-modal"
                role="dialog"
                aria-modal="true"
                aria-labelledby="diary-form-title"
              >
                <div className="diary-form-header">

                <div className="diary-form-heading">
                  <div className="diary-form-heading-icon" aria-hidden="true">
                    <Utensils size={24}/>
                  </div>

                  <div className="diary-form-heading-text">
                    <h2 id="diary-form-title">
                      {editingEntryId !== null
                        ? "Chỉnh sửa bữa ăn"
                        : "Thêm bữa ăn"}
                    </h2>

                    <p>
                      {editingEntryId !== null
                        ? "Cập nhật thực đơn và thông tin dinh dưỡng của bữa ăn."
                        : "Ghi lại những món ăn để theo dõi dinh dưỡng mỗi ngày."}
                    </p>
                  </div>
                </div>

                  <button
                    type="button"
                    className="diary-form-close"
                    onClick={closeAddForm}
                    disabled={savingMeal}
                    aria-label="Đóng form"
                  >
                    ×
                  </button>
                </div>

                <div className="diary-form-fields">
                  <div className="diary-form-info-grid">
                  <div className="diary-form-field">
                    <label htmlFor="diary-meal-date">
                      Ngày ăn
                    </label>

                    <input
                      id="diary-meal-date"
                      type="date"
                      value={mealDate}
                      onChange={(event) =>
                        setMealDate(event.target.value)
                      }
                      required
                    />

                    <small>
                      Nhấn vào biểu tượng lịch để chọn ngày ăn.
                      Bạn có thể ghi nhận bữa ăn cho ngày trước đó.
                    </small>
                  </div>

                  <div className="diary-form-field">
                    <label htmlFor="diary-meal-type">
                      Loại bữa ăn
                    </label>

                    <select
                      id="diary-meal-type"
                      value={mealType}
                      onChange={(event) =>
                        setMealType(event.target.value)
                      }
                    >
                      <option value="breakfast">Bữa sáng</option>
                      <option value="lunch">Bữa trưa</option>
                      <option value="dinner">Bữa tối</option>
                      <option value="snack">Ăn nhẹ</option>
                    </select>
                  </div>
                  </div>

                  <div className="diary-form-field">
                    <label htmlFor="diary-meal-notes">
                      Ghi chú (không bắt buộc)
                    </label>

                    <textarea
                      id="diary-meal-notes"
                      rows={3}
                      maxLength={2000}
                      placeholder="Ví dụ: Bữa ăn sau khi tập thể dục..."
                      value={mealNotes}
                      onChange={(event) =>
                        setMealNotes(event.target.value)
                      }
                    />
                  </div>

                  <div className="diary-form-food-section">
                    <h3>Danh sách món ăn</h3>

                    {mealFoods.map((food, index) => (
                      <div
                        className="diary-form-food-row"
                        key={index}
                      >

                        <div className="diary-food-card-header">
                          <div className="diary-food-card-title">
                            <span className="diary-food-card-icon" aria-hidden="true">
                              <Utensils size={20}/>
                            </span>

                            <strong>
                              Món ăn {String(index + 1).padStart(2, "0")}
                            </strong>
                          </div>

                          <button
                            type="button"
                            className="diary-remove-food-button diary-food-card-remove"
                            onClick={() => removeFoodRow(index)}
                            disabled={mealFoods.length === 1}
                            title="Xóa món ăn"
                            aria-label={`Xóa món ăn ${index + 1}`}
                          >
                            ×
                          </button>
                        </div>

                        <div className="diary-form-field">
                          <label htmlFor={`diary-food-${index}`}>
                            Tên món ăn {index + 1}
                          </label>

                          <input
                            id={`diary-food-${index}`}
                            type="text"
                            maxLength={150}
                            placeholder="Nhập tên món ăn: cơm, phở, gà..."
                            value={food.food_name}
                            onChange={(event) =>
                              handleSearchFood(index, event.target.value)
                            }
                            autoComplete="off"
                          />

                          {activeFoodIndex === index && (
                            <div className="diary-food-suggestions">
                              {searchingFoods && (
                                <div className="diary-food-searching">
                                  Đang tìm món ăn...
                                </div>
                              )}

                              {!searchingFoods &&
                                foodSuggestions.map((suggestion) => (
                                  <button
                                    key={suggestion.food_name}
                                    type="button"
                                    className="diary-food-suggestion"
                                    onClick={() =>
                                      handleSelectFood(index, suggestion)
                                    }
                                  >
                                    <strong>{suggestion.vietnamese_name}</strong>
                                    <small>{suggestion.food_name}</small>
                                  </button>
                                ))}
                            </div>
                          )}
                        </div>

                        <div className="diary-form-field">
                          <label htmlFor={`diary-grams-${index}`}>
                            Khối lượng (g)
                          </label>

                          <input
                            id={`diary-grams-${index}`}
                            type="number"
                            min="0.01"
                            max="100000"
                            step="0.01"
                            placeholder="150"
                            value={food.grams}
                            onChange={(event) =>
                              updateFoodRow(
                                index,
                                "grams",
                                event.target.value
                              )
                            }
                          />
                        </div>
                      </div>
                    ))}

                    <button
                      type="button"
                      className="diary-add-food-button"
                      onClick={addFoodRow}
                      disabled={mealFoods.length >= 50}
                    >
                      + Thêm món ăn
                    </button>
                  </div>
                </div>

                {formError && (
                  <div className="diary-form-error" role="alert">
                    {formError}
                  </div>
                )}

                <div className="diary-form-actions">
                  <button
                    type="button"
                    className="diary-form-cancel"
                    onClick={closeAddForm}
                    disabled={savingMeal}
                  >
                    Hủy
                  </button>

                  <button
                    type="button"
                    className="diary-form-save"
                    onClick={handleSaveMeal}
                    disabled={savingMeal}
                  >
                    {savingMeal
                      ? "Đang lưu..."
                      : editingEntryId !== null
                        ? "Lưu thay đổi"
                        : "Lưu bữa ăn"}
                  </button>
                </div>
              </div>
            </div>
          )}

          {entries.length === 0 ? (
            <div className="nutrition-diary-empty">
              <h3>Chưa có bữa ăn nào</h3>
              <p>
                Bạn chưa ghi nhận bữa ăn trong ngày này.
              </p>
            </div>
          ) : (
            <div className="nutrition-diary-list">
              {entries.map((entry) => (
                <article
                  className="nutrition-diary-entry"
                  key={entry.id}
                >
                  <div className="diary-entry-heading">
                    <div>
                      <h3>
                        {MEAL_LABELS[entry.meal_type] ||
                          entry.meal_type}
                      </h3>

                      {entry.notes && (
                        <p>{entry.notes}</p>
                      )}
                    </div>

                    <div className="diary-entry-heading-actions">
                      <strong>
                        {formatNumber(entry.total_calories)}
                        {" kcal"}
                      </strong>

                      <div className="diary-entry-buttons">
                        <button
                          type="button"
                          className="diary-edit-button"
                          onClick={() => openEditForm(entry)}
                          disabled={deletingEntryId !== null}
                        >
                          <Pencil size={15}/> Chỉnh sửa
                        </button>

                        <button
                          type="button"
                          className="diary-delete-button"
                          onClick={() => handleDeleteMeal(entry)}
                          disabled={deletingEntryId !== null}
                        >
                          <Trash2 size={15}/> {deletingEntryId === entry.id
                            ? "Đang xóa..."
                            : "Xóa"}
                        </button>
                      </div>
                    </div>
                  </div>

                  <div className="diary-entry-foods">
                    {entry.foods.map((food) => (
                      <div
                        className="diary-entry-food"
                        key={food.id}
                      >
                        <span>
                          {foodNameMap[food.food_name] || food.food_name}
                        </span>

                        <span>
                          {formatNumber(food.grams)} g
                        </span>

                        <strong>
                          {formatNumber(food.calories)}
                          {" kcal"}
                        </strong>
                      </div>
                    ))}
                  </div>

                  <div className="diary-entry-footer">
                    <span>
                      {entry.total_foods} món ăn
                    </span>

                    <span>
                      Protein: {formatNumber(entry.total_protein)} g
                      {" · "}
                      Carbs: {formatNumber(entry.total_carbs)} g
                      {" · "}
                      Fat: {formatNumber(entry.total_fat)} g
                    </span>
                  </div>
                </article>
              ))}
            </div>
          )}
        </>
      )}
    </section>
  );
}


export default NutritionDiary;
