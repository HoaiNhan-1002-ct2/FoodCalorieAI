import { useEffect, useState } from "react";
import { Target, Search, RefreshCw, ArrowLeft, Eye } from "lucide-react";
import { getAdminGoals, getAdminGoalDetail } from "../services/api";
import { GoalProgressCards } from "./NutritionGoals";
import { formatGoalNumber, vietnamToday } from "./nutritionGoalUtils";

export default function AdminGoals() {
  const [searchInput, setSearchInput] = useState("");
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [refreshKey, setRefreshKey] = useState(0);

  const [selectedId, setSelectedId] = useState(null);
  const [mealDate, setMealDate] = useState(vietnamToday);
  const [detail, setDetail] = useState(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [detailError, setDetailError] = useState("");
  const [detailRefresh, setDetailRefresh] = useState(0);

  useEffect(() => {
    let cancelled = false;

    async function load() {
      setLoading(true);
      setError("");
      setData(null);

      try {
        const result = await getAdminGoals({
          search, page, pageSize: 10,
        });

        if (!cancelled) {
          if (page > Math.max(1, result.total_pages)) {
            setPage(Math.max(1, result.total_pages));
          } else {
            setData(result);
          }
        }
      } catch (err) {
        if (!cancelled) {
          setError(err.message || "Không thể tải danh sách.");
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    load();
    return () => { cancelled = true; };
  }, [search, page, refreshKey]);

  useEffect(() => {
    if (selectedId === null) return;

    let cancelled = false;

    async function loadDetail() {
      setDetailLoading(true);
      setDetailError("");
      setDetail(null);

      try {
        const result = await getAdminGoalDetail(selectedId, mealDate);
        if (!cancelled) setDetail(result);
      } catch (err) {
        if (!cancelled) {
          setDetailError(err.message || "Không thể tải chi tiết.");
        }
      } finally {
        if (!cancelled) setDetailLoading(false);
      }
    }

    loadDetail();
    return () => { cancelled = true; };
  }, [selectedId, mealDate, detailRefresh]);

  if (selectedId !== null) {
    return (
      <div className="as-page">
        <div className="ng-toolbar">
          <button
            className="ng-button ng-secondary"
            onClick={() => setSelectedId(null)}
          >
            <ArrowLeft size={18} /> Quay lại danh sách
          </button>

          <label>
            Ngày theo dõi
            <input
              type="date"
              value={mealDate}
              onChange={(event) => {
                if (event.target.value) setMealDate(event.target.value);
              }}
            />
          </label>
        </div>

        {detailLoading ? (
          <div className="ng-state" role="status">Đang tải chi tiết...</div>
        ) : detailError ? (
          <div className="ng-state ng-error" role="alert">
            <p>{detailError}</p>
            <button
              className="ng-button"
              onClick={() => setDetailRefresh((value) => value + 1)}
            >
              Thử lại
            </button>
          </div>
        ) : detail && (
          <>
            <div className="ng-card">
              <h2>{detail.user.full_name}</h2>
              <p className="ng-muted">{detail.user.email}</p>
              <p>
                Trạng thái: {detail.user.is_active ? "Hoạt động" : "Đã khóa"}
              </p>
              <p>
                Mục tiêu: {detail.goal.is_configured
                  ? "Đã thiết lập"
                  : "Chưa thiết lập"}
              </p>
            </div>

            <h3>Tiến độ dinh dưỡng theo ngày</h3>
            <GoalProgressCards progress={detail.progress} />

            {!detail.has_diary_data && (
              <div className="ng-notice">
                Người dùng chưa ghi nhật ký trong ngày này.
              </div>
            )}

            <p className="ng-muted">
              Tiến độ được đối chiếu với mục tiêu hiện tại.
              Quản trị viên chỉ có quyền xem thông tin.
            </p>
          </>
        )}
      </div>
    );
  }

  return (
    <div className="as-page">
      <div className="ng-toolbar">
        <div>
          <h2>Quản lý mục tiêu dinh dưỡng</h2>
          <p className="ng-muted">
            Theo dõi các tài khoản đã thiết lập mục tiêu.
          </p>
        </div>

        <button
          className="ng-button ng-secondary"
          disabled={loading}
          onClick={() => setRefreshKey((value) => value + 1)}
        >
          <RefreshCw size={17} /> Làm mới
        </button>
      </div>

      <form
        className="as-search"
        onSubmit={(event) => {
          event.preventDefault();
          setPage(1);
          setSearch(searchInput.trim());
        }}
      >
        <input
          type="search"
          aria-label="Tìm người dùng"
          placeholder="Tìm theo họ tên hoặc email..."
          maxLength={150}
          value={searchInput}
          onChange={(event) => setSearchInput(event.target.value)}
        />

        <button type="submit" className="ng-button">
          <Search size={18} /> Tìm kiếm
        </button>

        <button
          type="button"
          className="ng-button ng-secondary"
          onClick={() => {
            setSearchInput("");
            setSearch("");
            setPage(1);
          }}
        >
          Xóa bộ lọc
        </button>
      </form>

      {loading ? (
        <div className="ng-state" role="status">Đang tải danh sách...</div>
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
          <p className="ng-muted">{data.total} tài khoản phù hợp</p>

          {data.items.length === 0 ? (
            <div className="ng-state">
              <Target size={48} strokeWidth={1.3} />
              <h3>Chưa có mục tiêu phù hợp</h3>
              <p>Mục tiêu sẽ xuất hiện sau khi người dùng thiết lập.</p>
            </div>
          ) : (
            <div className="ng-card as-table-wrap">
              <table className="as-table">
                <thead>
                  <tr>
                    <th>Người dùng</th>
                    <th>Calo/ngày</th>
                    <th>Protein</th>
                    <th>Carbs</th>
                    <th>Chất béo</th>
                    <th>Thao tác</th>
                  </tr>
                </thead>
                <tbody>
                  {data.items.map((item) => (
                    <tr key={item.user_id}>
                      <td>
                        <strong>{item.full_name}</strong>
                        <small>{item.email}</small>
                      </td>
                      <td>{formatGoalNumber(item.goal.daily_calories)} kcal</td>
                      <td>{formatGoalNumber(item.goal.daily_protein)} g</td>
                      <td>{formatGoalNumber(item.goal.daily_carbs)} g</td>
                      <td>{formatGoalNumber(item.goal.daily_fat)} g</td>
                      <td>
                        <button
                          className="ng-button ng-secondary"
                          onClick={() => {
                            setDetail(null);
                            setDetailError("");
                            setMealDate(vietnamToday());
                            setSelectedId(item.user_id);
                          }}
                        >
                          <Eye size={16} /> Chi tiết
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {data.total_pages > 1 && (
            <div className="as-pagination">
              <button
                className="ng-button ng-secondary"
                disabled={page <= 1}
                onClick={() => setPage((value) => value - 1)}
              >
                Trước
              </button>

              <span>Trang {page}/{data.total_pages}</span>

              <button
                className="ng-button ng-secondary"
                disabled={page >= data.total_pages}
                onClick={() => setPage((value) => value + 1)}
              >
                Tiếp
              </button>
            </div>
          )}
        </>
      )}
    </div>
  );
}
