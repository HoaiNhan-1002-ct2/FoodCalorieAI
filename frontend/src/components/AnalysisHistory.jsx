import { useEffect, useState } from "react";
import { History, ScanLine, Utensils, Flame, Scale, Search, Eye, Trash2, Download, RefreshCw } from "lucide-react";
import "./HistoryModern.css";

import {
  getAnalysisHistory,
  getAnalysisDetail,
  deleteAnalysisHistory,
} from "../services/api";

import { getVietnameseFoodName } from "../utils/foodNames";
import { useNotification } from "./useNotification";

const PAGE_SIZE = 7;

function formatNumber(value) {
  const number = Number(value);

  if (value == null || !Number.isFinite(number)) return "—";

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

  const [query, setQuery] = useState("");
  const [filter, setFilter] = useState("all");
  const offset = page * PAGE_SIZE;
  const visibleItems = items.filter(item => String(item.user_sequence).includes(query.trim().replace(/^#/, "")) && (filter === "all" || (filter === "found" ? item.total_detected > 0 : !item.total_detected)));
  const sum = key => items.reduce((total, item) => total + (Number(item[key]) || 0), 0);
  function exportCsv(record) {
    const cell = value => '"' + String(value ?? "").replace(/^[=+@-]/, match => "'" + match).replace(/"/g, '""') + '"';
    const rows = [["Lần phân tích", "Thời gian", "Món ăn", "Khối lượng (g)", "Năng lượng (kcal)", "Protein (g)", "Carbs (g)", "Chất béo (g)"], [record.user_sequence, formatDate(record.created_at), "Tổng", record.total_estimated_grams, record.total_calories, record.total_protein, record.total_carbs, record.total_fat], ...(record.foods || []).map(food => [record.user_sequence, formatDate(record.created_at), getVietnameseFoodName(food.food_name_vi || food.food_name || food.class_name), food.estimated_grams, food.calories, food.protein, food.carbs, food.fat])];
    const url = URL.createObjectURL(new Blob(["\uFEFF" + rows.map(row => row.map(cell).join(",")).join("\r\n")], {type:"text/csv;charset=utf-8"}));
    const link = document.createElement("a"); link.href = url; link.download = `phan-tich-${record.user_sequence}.csv`; document.body.appendChild(link); link.click(); link.remove(); setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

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
    <section className="history-section hm-page">
      <div className="history-heading">
        <div>
          <span className="analysis-eyebrow"><History size={18}/> LỊCH SỬ DINH DƯỠNG</span>
          <h2>Lịch sử phân tích món ăn</h2>
          <p>
            Theo dõi và xem lại các kết quả phân tích
            dinh dưỡng đã lưu.
          </p>
        </div>
      </div>

      <div className="hm-stats">
        {[[ScanLine,"Lượt phân tích",items.length],[Utensils,"Món nhận diện",sum("total_detected")],[Flame,"Năng lượng đã tính",formatNumber(sum("total_calories"))+" kcal"]].map(([Icon,label,value]) => <div key={label}><Icon size={23}/><span>{label}</span><strong>{loading ? "—" : value}</strong><small>Trang hiện tại</small></div>)}
      </div>
      <div className="hm-tools"><label><Search size={19}/><input aria-label="Tìm số lần phân tích trên trang" placeholder="Tìm số phân tích trên trang..." value={query} onChange={e=>setQuery(e.target.value)}/></label><select aria-label="Lọc kết quả trên trang" value={filter} onChange={e=>setFilter(e.target.value)}><option value="all">Tất cả kết quả</option><option value="found">Có món ăn</option><option value="empty">Không có món ăn</option></select><button type="button" disabled={loading || deletingId !== null || detailLoadingId !== null} onClick={()=>setRetryCount(n=>n+1)}><RefreshCw size={18}/> Làm mới</button></div>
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
          <div className="history-empty-icon"><History size={32}/></div>
          <h3>Chưa có lịch sử phân tích</h3>
          <p>
            Những lần phân tích món ăn được lưu
            sẽ xuất hiện tại đây.
          </p>
        </div>
      ) : (

        <div className="history-list">
          {visibleItems.length === 0 && <p className="hm-no-match">Không có kết quả phù hợp trên trang này.</p>}
          {visibleItems.map((item) => (
            <div className="history-record-group" key={item.id}>
              <article className="history-item history-record-card">
                <div className="history-item-info">
                  <div className="history-record-title">
                    <span className="history-record-icon"><ScanLine size={25}/></span>

                    <div>
                      <strong>Lần phân tích #{item.user_sequence}</strong>
                      <span className="history-record-date">
                        {formatDate(item.created_at)}
                      </span>
                    </div>
                  </div>

                  <div className="history-record-stats">
                    <span>
                      <Utensils size={17}/> <strong>{item.total_detected ?? 0}</strong> món ăn
                    </span>

                    <span><Scale size={17}/>
                      <strong>
                        {formatNumber(item.total_estimated_grams)}
                      </strong>{" "}
                      g
                    </span>

                    <span className="history-record-calories"><Flame size={17}/>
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
                    <Eye size={17}/> {detailLoadingId === item.id
                      ? "Đang tải..."
                      : selected?.id === item.id
                        ? "Thu gọn"
                        : "Xem chi tiết"}
                  </button>

                  <button
                    type="button"
                    className="history-delete"
                    onClick={() => handleDelete(item.id)}
                    disabled={deletingId !== null || detailLoadingId !== null}
                  >
                    <Trash2 size={17}/> {deletingId === item.id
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

                    <div className="hm-detail-actions"><button type="button" className="history-view-button" onClick={()=>exportCsv(selected)}><Download size={17}/> Xuất CSV</button><button
                      type="button"
                      className="history-close-button"
                      onClick={() => setSelected(null)}
                    >
                      Đóng
                    </button></div>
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
              page === 0 || loading || deletingId !== null || detailLoadingId !== null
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
              detailLoadingId !== null ||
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
