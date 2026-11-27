
import { useEffect, useState } from "react";

import {
  getAnalysisHistory,
  getAnalysisDetail,
  deleteAnalysisHistory,
} from "../services/api";

import { getVietnameseFoodName } from "../utils/foodNames";
import { useNotification } from "./NotificationProvider";

const PAGE_SIZE = 7;

function formatNumber(value) {
  const number = Number(value);

  if (!Number.isFinite(number)) return "—";

  return number.toLocaleString("vi-VN", {
    maximumFractionDigits: 2,
  });
}

function formatDate(value) {
  if (!value) return "Không xác định";

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return String(value);
  }

  return date.toLocaleString("vi-VN");
}

function AnalysisHistory() {
  const [items, setItems] = useState([]);
  const [selected, setSelected] = useState(null);
  const [page, setPage] = useState(0);
  const [loading, setLoading] = useState(true);
  const [detailLoadingId, setDetailLoadingId] = useState(null);
  const [detailError, setDetailError] = useState(null);
  const [deletingId, setDeletingId] = useState(null);
  const [error, setError] = useState("");
  const [retryCount, setRetryCount] = useState(0);
  const { notify, confirm } = useNotification();

  const offset = page * PAGE_SIZE;

  useEffect(() => {
    let cancelled = false;

    async function loadHistory() {
      setLoading(true);
      setError("");
      setSelected(null);
      setDetailError(null);
      setItems([]);

      try {
        const data = await getAnalysisHistory(
          PAGE_SIZE,
          offset
        );

        if (!cancelled) {
          setItems(
            Array.isArray(data.items) ? data.items : []
          );
        }
      } catch (err) {
        if (!cancelled) {
          setError(err.message);
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    loadHistory();

    return () => {
      cancelled = true;
    };
  }, [offset, retryCount]);


  async function handleViewDetail(id) {
    if (detailLoadingId !== null) return;

    setDetailLoadingId(id);
    setDetailError(null);
    setSelected(null);

    try {
      const data = await getAnalysisDetail(id);
      setSelected(data);
    } catch (err) {
      const message =
        err instanceof Error
          ? err.message
          : "Không thể tải chi tiết phân tích.";

      setDetailError({
        id,
        message,
      });
    } finally {
      setDetailLoadingId(null);
    }
  }

  async function handleDelete(id) {
    if (deletingId !== null || detailLoadingId !== null) {
      return;
    }

    const confirmed = await confirm({
      title: "Xóa lịch sử phân tích",
      message:
        "Bạn có chắc chắn muốn xóa kết quả phân tích này? Thao tác này không thể hoàn tác.",
      confirmText: "Xóa lịch sử",
      cancelText: "Hủy",
      danger: true,
    });

    if (!confirmed) return;

    setDeletingId(id);
    setError("");

    try {
      await deleteAnalysisHistory(id);
    } catch (err) {
      const message =
        err instanceof Error
          ? err.message
          : "Không thể xóa lịch sử phân tích.";

      setError(message);
      notify(message, "error");
      setDeletingId(null);
      return;
    }

    // Xóa thành công: cập nhật giao diện ngay
    setItems((current) =>
      current.filter((item) => item.id !== id)
    );

    setSelected((current) =>
      current?.id === id ? null : current
    );

    setDetailError((current) =>
      current?.id === id ? null : current
    );

    notify("Đã xóa lịch sử phân tích thành công.", "success");

    try {
      const data = await getAnalysisHistory(PAGE_SIZE, offset);

      const nextItems = Array.isArray(data.items)
        ? data.items
        : [];

      if (nextItems.length === 0 && page > 0) {
        setPage((current) => current - 1);
      } else {
        setItems(nextItems);
      }
    } catch (err) {
      const message =
        err instanceof Error
          ? err.message
          : "Không thể cập nhật danh sách lịch sử.";

      setError(
        `Đã xóa thành công nhưng không thể tải lại danh sách: ${message}`
      );
    } finally {
      setDeletingId(null);
    }
  }

  return (
    <section className="history-section">
      <div className="history-heading">
        <div>
          <span className="analysis-eyebrow">
            ANALYSIS HISTORY
          </span>
          <h2>Lịch sử phân tích món ăn</h2>
          <p>
            Theo dõi và xem lại các kết quả phân tích
            dinh dưỡng đã lưu.
          </p>
        </div>
      </div>

      {error && (
        <p className="error-message" role="alert">
          {error}
        </p>
      )}

      {loading ? (
        <div className="history-state" role="status">
          <div className="history-loading-spinner" />
          <p>Đang tải lịch sử phân tích...</p>
        </div>
      ) : error && items.length === 0 ? (
        <div className="history-state">
          <h3>Không thể tải lịch sử phân tích</h3>
          <p>Vui lòng kiểm tra kết nối hoặc thử lại.</p>

          <button
            type="button"
            className="history-retry-button"
            onClick={() => setRetryCount((current) => current + 1)}
          >
            Thử lại
          </button>
        </div>
      ) : items.length === 0 ? (
        <div className="history-state history-empty">
          <div className="history-empty-icon">◈</div>
          <h3>Chưa có lịch sử phân tích</h3>
          <p>
            Những lần phân tích món ăn được lưu
            sẽ xuất hiện tại đây.
          </p>
        </div>
      ) : (

        <div className="history-list">
          {items.map((item) => (
            <div className="history-record-group" key={item.id}>
              <article className="history-item history-record-card">
                <div className="history-item-info">
                  <div className="history-record-title">
                    <span className="history-record-icon">◈</span>

                    <div>
                      <strong>Lần phân tích #{item.user_sequence}</strong>
                      <span className="history-record-date">
                        {formatDate(item.created_at)}
                      </span>
                    </div>
                  </div>

                  <div className="history-record-stats">
                    <span>
                      <strong>{item.total_detected ?? 0}</strong> món ăn
                    </span>

                    <span>
                      <strong>
                        {formatNumber(item.total_estimated_grams)}
                      </strong>{" "}
                      g
                    </span>

                    <span className="history-record-calories">
                      <strong>
                        {formatNumber(item.total_calories)}
                      </strong>{" "}
                      kcal
                    </span>
                  </div>
                </div>

                <div className="history-actions">
                  <button
                    type="button"
                    className="history-view-button"
                    onClick={() => {
                      if (selected?.id === item.id) {
                        setSelected(null);
                        setDetailError(null);
                      } else {
                        handleViewDetail(item.id);
                      }
                    }}
                    disabled={detailLoadingId !== null || deletingId !== null}
                    aria-expanded={selected?.id === item.id}
                  >
                    {detailLoadingId === item.id
                      ? "Đang tải..."
                      : selected?.id === item.id
                        ? "Thu gọn"
                        : "Xem chi tiết"}
                  </button>

                  <button
                    type="button"
                    className="history-delete"
                    onClick={() => handleDelete(item.id)}
                    disabled={deletingId !== null}
                  >
                    {deletingId === item.id
                      ? "Đang xóa..."
                      : "Xóa"}
                  </button>
                </div>
              </article>

              {detailError?.id === item.id && (
                <div
                  className="history-detail-error"
                  role="alert"
                >
                  <p>
                    Không thể tải chi tiết phân tích:{" "}
                    {detailError.message}
                  </p>

                  <button
                    type="button"
                    className="history-retry-button"
                    onClick={() => handleViewDetail(item.id)}
                    disabled={detailLoadingId !== null}
                  >
                    Thử lại
                  </button>
                </div>
              )}

              {selected?.id === item.id && (
                <div className="history-detail history-inline-detail">
                  <div className="history-detail-heading">
                    <div>
                      <span className="analysis-eyebrow">
                        ANALYSIS DETAILS
                      </span>
                      <h3>Chi tiết phân tích #{selected.user_sequence}</h3>
                    </div>

                    <button
                      type="button"
                      className="history-close-button"
                      onClick={() => setSelected(null)}
                    >
                      Đóng
                    </button>
                  </div>

                  <div className="history-detail-summary">
                    {[
                      {
                        label: "Tổng khối lượng",
                        value: selected.total_estimated_grams,
                        unit: "g",
                      },
                      {
                        label: "Năng lượng",
                        value: selected.total_calories,
                        unit: "kcal",
                        highlight: true,
                      },
                      {
                        label: "Protein",
                        value: selected.total_protein,
                        unit: "g",
                      },
                      {
                        label: "Carbs",
                        value: selected.total_carbs,
                        unit: "g",
                      },
                      {
                        label: "Chất béo",
                        value: selected.total_fat,
                        unit: "g",
                      },
                    ].map((stat) => (
                      <div
                        key={stat.label}
                        className={`history-summary-card ${
                          stat.highlight ? "highlight" : ""
                        }`}
                      >
                        <span>{stat.label}</span>
                        <strong>
                          {formatNumber(stat.value)} {stat.unit}
                        </strong>
                      </div>
                    ))}
                  </div>

                  <h4 className="history-foods-title">
                    Danh sách món ăn
                  </h4>

                  {Array.isArray(selected.foods) &&
                  selected.foods.length > 0 ? (
                    <div className="history-foods">
                      {selected.foods.map((food, index) => (
                        <div
                          key={food.id ?? index}
                          className="history-food history-food-card"
                        >
                          <div className="history-food-name">
                            <span className="history-food-number">
                              {index + 1}
                            </span>

                            <strong>
                              {getVietnameseFoodName(
                                food.food_name_vi ||
                                food.food_name ||
                                food.class_name
                              )}
                            </strong>
                          </div>

                          <div className="history-food-values">
                            <span>
                              {formatNumber(food.estimated_grams)} g
                            </span>

                            <strong>
                              {formatNumber(food.calories)} kcal
                            </strong>
                          </div>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="info-message">
                      Không có dữ liệu chi tiết món ăn.
                    </p>
                  )}
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {!loading &&
        !error &&
        (page > 0 || items.length === PAGE_SIZE) && (
        <div className="history-pagination">
          <button
            type="button"
            disabled={
              page === 0 || loading || deletingId !== null
            }
            onClick={() =>
              setPage((current) => current - 1)
            }
          >
            ← Trang trước
          </button>

          <span>Trang {page + 1}</span>

          <button
            type="button"
            disabled={
              loading ||
              deletingId !== null ||
              items.length < PAGE_SIZE
            }
            onClick={() =>
              setPage((current) => current + 1)
            }
          >
            Trang sau →
          </button>
        </div>
      )}
    </section>
  );
}

export default AnalysisHistory;
