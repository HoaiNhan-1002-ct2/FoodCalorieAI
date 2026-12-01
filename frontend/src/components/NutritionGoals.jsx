import { useEffect, useState } from "react";
import { Target, Save, RefreshCw, ChevronLeft, ChevronRight, CalendarDays, ChartNoAxesCombined, Settings2, Info } from "lucide-react";
import { motion } from "motion/react";
import {
  getNutritionGoalProgress,
  saveNutritionGoal,
} from "../services/api";
import { useNotification } from "./useNotification";
import "./NutritionGoals.css";
import "./GoalsModern.css";

import { NUTRIENTS, vietnamToday, formatGoalNumber } from "./nutritionGoalUtils";

function goalToForm(goal) {
  return Object.fromEntries(
    NUTRIENTS.map(({ key }) => [
      `daily_${key}`,
      String(goal[`daily_${key}`]),
    ])
  );
}

export function GoalProgressCards({ progress }) {
  if (!progress) return null;

  return (
    <div className="ng-progress-grid">
      {NUTRIENTS.map(({ key, label, unit, color, Icon }) => {
        const item = progress[key];
        if (!item) return null;

        const percentage = Math.max(
          0, Math.min(100, item.percentage)
        );

        return (
          <div className="ng-card ng-progress-card" key={key}>
            <div className="ng-progress-heading">
              <span className="ng-icon" style={{ color }}>
                <Icon size={23} />
              </span>
              <strong>{label}</strong>
              <span style={{ color }}>
                {formatGoalNumber(item.percentage)}%
              </span>
            </div>

            <div className="ng-progress-value">
              {formatGoalNumber(item.consumed)}
              <small> / {formatGoalNumber(item.target)} {unit}</small>
            </div>

            <div
              className="ng-progress-track"
              role="progressbar"
              aria-label={label}
              aria-valuemin={0}
              aria-valuemax={100}
              aria-valuenow={percentage}
            >
              <motion.div
                initial={{ width: 0 }}
                animate={{ width: `${percentage}%` }}
                transition={{ duration: 0.6 }}
                style={{
                  background: item.exceeded > 0 ? "#dc2626" : color,
                }}
              />
            </div>

            <p className={item.exceeded > 0 ? "ng-exceeded" : "ng-muted"}>
              {item.exceeded > 0
                ? `Vượt ${formatGoalNumber(item.exceeded)} ${unit}`
                : `Còn lại ${formatGoalNumber(item.remaining)} ${unit}`}
            </p>
          </div>
        );
      })}
    </div>
  );
}

export default function NutritionGoals() {
  const { notify } = useNotification();

  const [mealDate, setMealDate] = useState(vietnamToday);
  const [data, setData] = useState(null);
  const [form, setForm] = useState({});
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [refreshKey, setRefreshKey] = useState(0);

  useEffect(() => {
    let cancelled = false;

    async function load() {
      setLoading(true);
      setError("");
      setData(null);

      try {
        const result = await getNutritionGoalProgress(mealDate);

        if (!cancelled) {
          setData(result);
          setForm(goalToForm(result.goal));
        }
      } catch (err) {
        if (!cancelled) {
          setError(err.message || "Không thể tải mục tiêu.");
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    load();

    return () => {
      cancelled = true;
    };
  }, [mealDate, refreshKey]);

  function shiftDate(offset) {
    setMealDate((current) => {
      const date = new Date(current + "T12:00:00Z");
      date.setUTCDate(date.getUTCDate() + offset);
      return date.toISOString().slice(0, 10);
    });
  }

  function getSelectedDateLabel() {
    const today = vietnamToday();

    const yesterday = new Date(today + "T12:00:00Z");
    yesterday.setUTCDate(yesterday.getUTCDate() - 1);

    const tomorrow = new Date(today + "T12:00:00Z");
    tomorrow.setUTCDate(tomorrow.getUTCDate() + 1);

    if (mealDate === today) {
      return "Hôm nay";
    }

    if (mealDate === yesterday.toISOString().slice(0, 10)) {
      return "Hôm qua";
    }

    if (mealDate === tomorrow.toISOString().slice(0, 10)) {
      return "Ngày mai";
    }

    return mealDate.split("-").reverse().join("/");
  }

  async function handleSave(event) {
    event.preventDefault();
    if (saving || loading) return;

    const payload = {};

    for (const { key, label, max } of NUTRIENTS) {
      const field = `daily_${key}`;
      const value = Number(form[field]);

      if (
        !Number.isFinite(value) ||
        value < 0.01 ||
        value > max ||
        Math.abs(value * 100 - Math.round(value * 100)) > 0.000001
      ) {
        notify(`${label}: giá trị không hợp lệ.`, "error");
        return;
      }

      payload[field] = value;
    }

    setSaving(true);

    try {
      await saveNutritionGoal(payload);
      notify("Đã lưu mục tiêu dinh dưỡng.", "success");
      setRefreshKey((value) => value + 1);
    } catch (err) {
      notify(err.message || "Không thể lưu mục tiêu.", "error");
    } finally {
      setSaving(false);
    }
  }

  return (
    <motion.section
      className="ng-page gm-page"
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
    >
      <div className="ng-hero">
        <div className="gm-hero-content">
          <span className="ng-eyebrow">
            <Target size={18} />
            KẾ HOẠCH DINH DƯỠNG
          </span>

          <h1>Mục tiêu dinh dưỡng</h1>

          <p>
            Thiết lập mục tiêu và theo dõi tiến độ
            dinh dưỡng mỗi ngày.
          </p>
        </div>

        <div className="gm-date">
          <button
            type="button"
            aria-label="Ngày trước"
            title="Ngày trước"
            disabled={saving}
            onClick={() => shiftDate(-1)}
          >
            <ChevronLeft size={20} />
          </button>

          <input
            type="date"
            aria-label="Ngày theo dõi"
            value={mealDate}
            disabled={saving}
            onChange={(event) => {
              if (event.target.value) {
                setMealDate(event.target.value);
              }
            }}
          />

          <button
            type="button"
            aria-label="Ngày sau"
            title="Ngày sau"
            disabled={saving}
            onClick={() => shiftDate(1)}
          >
            <ChevronRight size={20} />
          </button>

          <button
            type="button"
            disabled={saving}
            onClick={() => setMealDate(vietnamToday())}
            title="Quay về ngày hôm nay"
            aria-label="Quay về ngày hôm nay"
          >
            {getSelectedDateLabel()}
          </button>
        </div>
      </div>

      <div className="gm-toolbar">
        <span className="gm-date-caption">
          <CalendarDays size={18} />
          Theo dõi dinh dưỡng hằng ngày
        </span>

        <button
          type="button"
          className="ng-button ng-secondary"
          disabled={loading || saving}
          onClick={() => setRefreshKey((value) => value + 1)}
        >
          <RefreshCw size={17} />
          Làm mới
        </button>
      </div>

      {loading ? (
        <div className="ng-state" role="status">
          Đang tải dữ liệu dinh dưỡng...
        </div>
      ) : error ? (
        <div className="ng-state ng-error" role="alert">
          <p>{error}</p>
          <button
            className="ng-button"
            onClick={() => setRefreshKey((value) => value + 1)}
          >
            Thử lại
          </button>
        </div>
      ) : data && (
        <>
          {!data.goal.is_configured && (
            <div className="ng-notice"><Info size={20} />
              Bạn chưa thiết lập mục tiêu. Hệ thống đang sử dụng
              các giá trị mặc định để tham khảo.
            </div>
          )}

          <h2 className="gm-section-title"><ChartNoAxesCombined size={24} /> Tiến độ dinh dưỡng</h2>

          <GoalProgressCards progress={data.progress} />

          {!data.has_diary_data && (
            <div className="ng-notice"><Info size={20} />
              Chưa có dữ liệu nhật ký ăn uống trong ngày đã chọn.
            </div>
          )}

          <div className="ng-card gm-settings">
            <h2 className="gm-section-title"><Settings2 size={24} /> Thiết lập mục tiêu hằng ngày</h2>
            <p className="ng-muted">
              Điều chỉnh các chỉ tiêu phù hợp với nhu cầu của bạn.
            </p>

            <form onSubmit={handleSave}>
              <div className="ng-form-grid">
                {NUTRIENTS.map(({ key, label, unit, max, color, Icon }) => (
                  <label key={key} className="gm-field" style={{ "--gm-accent": color }}>
                    <span className="ng-field-label">
                      <span className="gm-field-icon"><Icon size={23} /></span><span>{label}<small>Mục tiêu mỗi ngày ({unit})</small></span>
                    </span>

                    <input
                      type="number"
                      min="0.01"
                      max={max}
                      step="0.01"
                      required
                      disabled={saving}
                      value={form[`daily_${key}`] ?? ""}
                      onChange={(event) =>
                        setForm((current) => ({
                          ...current,
                          [`daily_${key}`]: event.target.value,
                        }))
                      }
                    />
                  </label>
                ))}
              </div>

              <button
                className="ng-button"
                type="submit"
                disabled={saving}
              >
                <Save size={18} />
                {saving ? "Đang lưu..." : "Lưu mục tiêu dinh dưỡng"}
              </button>
            </form>
          </div>

          <p className="ng-muted gm-footnote">
            Tiến độ được tính từ nhật ký ăn uống và mục tiêu
            hiện tại, không phải tổng lượng calo trong lịch sử phân tích.
            Các chỉ tiêu mặc định chỉ mang tính tham khảo.
          </p>
        </>
      )}
    </motion.section>
  );
}
