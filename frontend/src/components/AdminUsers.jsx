
import { useEffect, useRef, useState } from "react";
import { Users, UserRound, ShieldCheck, RefreshCw, Search, Eye, Lock, Unlock, X } from "lucide-react";
import {
  getAdminUsers,
  updateAdminUserStatus,
  getAdminUserDetail,
  getAdminUserStatistics,
} from "../services/api";
import { useNotification } from "./useNotification";

function formatDate(value) {
  if (!value) return "—";

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return String(value);
  }

  return date.toLocaleString("vi-VN");
}

function AdminUsers() {
  const [users, setUsers] = useState([]);
  const [allUsers, setAllUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [refreshKey, setRefreshKey] = useState(0);
  const [updatingUserId, setUpdatingUserId] = useState(null);
  const { notify, confirm } = useNotification();
  const [searchInput, setSearchInput] = useState("");
  const [search, setSearch] = useState("");
  const [roleFilter, setRoleFilter] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [selectedUserId, setSelectedUserId] = useState(null);
  const [selectedUser, setSelectedUser] = useState(null);
  const [userStatistics, setUserStatistics] = useState(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [detailError, setDetailError] = useState("");
  const [detailRefreshKey, setDetailRefreshKey] = useState(0);

  const PAGE_SIZE = 5;
  const [currentPage, setCurrentPage] = useState(1);

  const detailCloseRef = useRef(null);
  const detailTriggerRef = useRef(null);

  useEffect(() => {
    let cancelled = false;

    async function loadUsers() {
      setLoading(true);
      setError("");

      try {
        const [filteredData, allData] = await Promise.all([
          getAdminUsers({
            search,
            role: roleFilter,
            is_active:
              statusFilter === ""
                ? undefined
                : statusFilter === "true",
          }),
          getAdminUsers(),
        ]);

        if (!cancelled) {
          setUsers(Array.isArray(filteredData) ? filteredData : []);
          setAllUsers(Array.isArray(allData) ? allData : []);
        }
      } catch (err) {
        if (!cancelled) {
          setUsers([]);
          setAllUsers([]);
          setError(
            err instanceof Error
              ? err.message
              : "Không thể tải danh sách người dùng."
          );
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    loadUsers();

    return () => {
      cancelled = true;
    };
  }, [refreshKey, search, roleFilter, statusFilter]);

  useEffect(() => {
    if (selectedUserId === null) return;

    const previousFocus = detailTriggerRef.current;

    detailCloseRef.current?.focus();

    function handleKeyDown(event) {
      if (event.key === "Escape") {
        setSelectedUserId(null);
      }

      if (event.key === "Tab") {
        const modal = detailCloseRef.current?.closest(
          ".admin-detail-modal"
        );

        if (!modal) return;

        const focusable = Array.from(
          modal.querySelectorAll(
            'button:not([disabled]), a[href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'
          )
        );

        if (focusable.length === 0) return;

        const first = focusable[0];
        const last = focusable[focusable.length - 1];

        if (event.shiftKey && document.activeElement === first) {
          event.preventDefault();
          last.focus();
        } else if (
          !event.shiftKey &&
          document.activeElement === last
        ) {
          event.preventDefault();
          first.focus();
        }
      }
    }

    document.addEventListener("keydown", handleKeyDown);

    return () => {
      document.removeEventListener("keydown", handleKeyDown);

      requestAnimationFrame(() => {
        if (previousFocus?.isConnected) {
          previousFocus.focus();
        }
      });
    };
  }, [selectedUserId]);

  const totalUsers = allUsers.length;

  useEffect(() => {
    if (selectedUserId === null) {
      return;
    }

    let cancelled = false;

    async function loadUserDetail() {
      setDetailLoading(true);
      setDetailError("");
      setSelectedUser(null);
      setUserStatistics(null);

      try {
        const [userData, statisticsData] = await Promise.all([
          getAdminUserDetail(selectedUserId),
          getAdminUserStatistics(selectedUserId),
        ]);

        if (!cancelled) {
          setSelectedUser(userData);
          setUserStatistics(statisticsData);
        }
      } catch (err) {
        if (!cancelled) {
          setDetailError(
            err instanceof Error
              ? err.message
              : "Không thể tải thông tin tài khoản."
          );
        }
      } finally {
        if (!cancelled) {
          setDetailLoading(false);
        }
      }
    }

    loadUserDetail();

    return () => {
      cancelled = true;
    };
  }, [selectedUserId, detailRefreshKey]);

  const userCount = allUsers.filter(
    (user) => user.role === "user"
  ).length;

  const adminCount = allUsers.filter(
    (user) => user.role === "admin"
  ).length;

  // Tổng số trang
  const totalPages = Math.max(
    1,
    Math.ceil(users.length / PAGE_SIZE)
  );

  // Trang hợp lệ khi số lượng tài khoản thay đổi
  const safeCurrentPage = Math.min(currentPage, totalPages);

  // Vị trí bắt đầu của trang hiện tại
  const startIndex = (safeCurrentPage - 1) * PAGE_SIZE;

  // Danh sách tài khoản của trang hiện tại
  const paginatedUsers = users.slice(
    startIndex,
    startIndex + PAGE_SIZE
  );

  async function handleToggleUserStatus(user) {
    if (user.role === "admin" || updatingUserId !== null) {
      return;
    }

    const nextStatus = !user.is_active;
    const action = nextStatus ? "mở khóa" : "khóa";

    const confirmed = await confirm({
      title: nextStatus ? "Mở khóa tài khoản" : "Khóa tài khoản",
      message: `Bạn có chắc muốn ${action} tài khoản "${user.full_name}" không?`,
      confirmText: nextStatus ? "Mở khóa" : "Khóa tài khoản",
      cancelText: "Hủy",
      danger: !nextStatus,
    });

    if (!confirmed) return;

    setUpdatingUserId(user.id);
    setError("");

    try {
      const updatedUser = await updateAdminUserStatus(
        user.id,
        nextStatus
      );

      notify(
        `Đã ${action} tài khoản "${user.full_name}" thành công.`,
        "success"
      );

      // Cập nhật toàn bộ danh sách tài khoản
      setAllUsers((currentUsers) =>
        currentUsers.map((item) =>
          item.id === updatedUser.id ? updatedUser : item
        )
      );

      // Cập nhật danh sách đang hiển thị
      setUsers((currentUsers) => {
        const updatedUsers = currentUsers.map((item) =>
          item.id === updatedUser.id ? updatedUser : item
        );

        // Không lọc theo trạng thái: giữ nguyên danh sách
        if (statusFilter === "") {
          return updatedUsers;
        }

        // Có lọc theo trạng thái: chỉ giữ tài khoản phù hợp
        const requiredStatus = statusFilter === "true";

        return updatedUsers.filter(
          (item) => item.is_active === requiredStatus
        );
      });
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Không thể cập nhật trạng thái tài khoản."
      );

      notify(
        err instanceof Error
          ? err.message
          : "Không thể cập nhật trạng thái tài khoản.",
        "error"
      );
    } finally {
      setUpdatingUserId(null);
    }
  }

  return (
    <section className="admin-dashboard">
      <div className="admin-heading">
        <div>
          <h2>Quản lý tài khoản</h2>
          <p>
            Quản lý và theo dõi tài khoản FoodCalorieAI.
          </p>
        </div>

        <button
          type="button"
          onClick={() =>
            setRefreshKey((current) => current + 1)
          }
          disabled={loading}
        >
          <RefreshCw size={17} /> {loading ? "Đang tải..." : "Làm mới"}
        </button>
      </div>

      {loading ? (
        <div className="admin-loading-state" role="status">
          <div className="admin-loading-spinner" aria-hidden="true" />

          <h3>Đang tải dữ liệu...</h3>

          <p>
            Vui lòng chờ trong khi hệ thống tải
            danh sách tài khoản.
          </p>
        </div>
      ) : error ? (
        <div className="admin-error-state" role="alert">
          <h3>Không thể tải dữ liệu</h3>

          <p>{error}</p>

          <button
            type="button"
            onClick={() =>
              setRefreshKey((current) => current + 1)
            }
          >
            Thử lại
          </button>
        </div>
      ) : (
        <>
                <div className="admin-stats">
            <div className="admin-stat-card">
              <Users size={24} /><span>Tổng tài khoản</span>
              <strong>{totalUsers}</strong>
            </div>

            <div className="admin-stat-card">
              <UserRound size={24} /><span>Người dùng</span>
              <strong>{userCount}</strong>
            </div>

            <div className="admin-stat-card">
              <ShieldCheck size={24} /><span>Quản trị viên</span>
              <strong>{adminCount}</strong>
            </div>
          </div>

          <div className="admin-users-heading">
            <h3>Danh sách tài khoản</h3>
            <span>{users.length} tài khoản</span>
          </div>

          <form
            className="admin-filters"
            onSubmit={(event) => {
              event.preventDefault();
              setCurrentPage(1);
              setSearch(searchInput.trim());
            }}
          >
            <div className="admin-filter-fields">
              <div className="admin-filter-group admin-search-group">
                <label htmlFor="admin-search">Tìm tài khoản</label>
                <input
                  id="admin-search"
                  type="search"
                  value={searchInput}
                  onChange={(event) => setSearchInput(event.target.value)}
                  placeholder="Nhập họ tên hoặc email..."
                />
              </div>

              <div className="admin-filter-group">
                <label htmlFor="admin-role">Vai trò</label>
                <select
                  id="admin-role"
                  value={roleFilter}
                  onChange={(event) => {
                    setCurrentPage(1);
                    setRoleFilter(event.target.value);
                  }}
                >
                  <option value="">Tất cả vai trò</option>
                  <option value="user">Người dùng</option>
                  <option value="admin">Quản trị viên</option>
                </select>
              </div>

              <div className="admin-filter-group">
                <label htmlFor="admin-status">Trạng thái</label>
                <select
                  id="admin-status"
                  value={statusFilter}
                  onChange={(event) => {
                    setCurrentPage(1);
                    setStatusFilter(event.target.value);
                  }}
                >
                  <option value="">Tất cả trạng thái</option>
                  <option value="true">Hoạt động</option>
                  <option value="false">Đã khóa</option>
                </select>
              </div>
            </div>

            <div className="admin-filter-actions">
              <button
                type="button"
                className="admin-filter-reset"
                onClick={() => {
                  setCurrentPage(1);
                  setSearchInput("");
                  setSearch("");
                  setRoleFilter("");
                  setStatusFilter("");
                }}
              >
                Xóa bộ lọc
              </button>

              <button
                type="submit"
                className="admin-filter-submit"
              >
                <Search size={17} /> Tìm kiếm
              </button>
            </div>
          </form>

          {users.length === 0 ? (
            <p>Không tìm thấy tài khoản phù hợp.</p>
          ) : (
            <div className="admin-table-wrapper">
              <table className="admin-users-table">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Họ và tên</th>
                    <th>Email</th>
                    <th>Vai trò</th>
                    <th>Trạng thái</th>
                    <th>Ngày tạo</th>
                    <th>Thao tác</th>
                  </tr>
                </thead>

                <tbody>
                  {paginatedUsers.map((user) => (
                    <tr key={user.id}>
                      <td>#{user.id}</td>

                      <td>
                        <strong>
                          {user.full_name || "—"}
                        </strong>
                      </td>

                      <td>{user.email}</td>

                      <td>
                        <span
                          className={
                            user.role === "admin"
                              ? "admin-role admin-role-admin"
                              : "admin-role admin-role-user"
                          }
                        >
                          {user.role === "admin"
                            ? "Quản trị viên"
                            : "Người dùng"}
                        </span>
                      </td>

                      <td>
                        <span
                          className={
                            user.is_active
                              ? "admin-status admin-status-active"
                              : "admin-status admin-status-inactive"
                          }
                        >
                          {user.is_active
                            ? "Hoạt động"
                            : "Đã khóa"}
                        </span>
                      </td>

                      <td>
                        {formatDate(user.created_at)}
                      </td>

                      <td>
                        <div className="admin-row-actions">
                          <button
                            type="button"
                            className="admin-action-button admin-action-detail"
                            onClick={(event) => {
                              detailTriggerRef.current = event.currentTarget;
                              setSelectedUserId(user.id);
                            }}
                          >
                            <Eye size={16} /> Chi tiết
                          </button>

                          {user.role !== "admin" && (
                            <button
                              type="button"
                              className={
                                user.is_active
                                  ? "admin-action-button admin-action-lock"
                                  : "admin-action-button admin-action-unlock"
                              }
                              disabled={updatingUserId !== null}
                              onClick={() => handleToggleUserStatus(user)}
                            >
                              {user.is_active ? <Lock size={15} /> : <Unlock size={15} />}
                              {updatingUserId === user.id
                                ? "Đang xử lý..."
                                : user.is_active
                                  ? "Khóa"
                                  : "Mở khóa"}
                            </button>
                          )}
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>

              <div className="admin-pagination">
                <div className="admin-pagination-controls">
                  <button
                    type="button"
                    disabled={safeCurrentPage === 1}
                    onClick={() =>
                      setCurrentPage(safeCurrentPage - 1)
                    }
                  >
                    ← Trước
                  </button>

                  <span>
                    Trang {safeCurrentPage} / {totalPages}
                  </span>

                  <button
                    type="button"
                    disabled={safeCurrentPage === totalPages}
                    onClick={() =>
                      setCurrentPage(safeCurrentPage + 1)
                    }
                  >
                    Tiếp →
                  </button>
                </div>
              </div>
            </div>
          )}
        </>
      )}
          {selectedUserId !== null && (
        <div className="admin-detail-overlay">
          <div
            className="admin-detail-modal"
            role="dialog"
            aria-modal="true"
            aria-labelledby="admin-detail-title"
          >
            <div className="admin-detail-header">
              <div>
                <h3 id="admin-detail-title">
                  Chi tiết tài khoản
                </h3>
                <p>Thông tin và thống kê phân tích món ăn</p>
              </div>

              <button
                ref={detailCloseRef}
                type="button"
                className="admin-detail-close"
                aria-label="Đóng hộp thoại"
                onClick={() => setSelectedUserId(null)}
              >
                <X size={22} />
              </button>
            </div>

            {detailLoading ? (
              <div className="admin-detail-loading" role="status">
                <div
                  className="admin-loading-spinner"
                  aria-hidden="true"
                />

                <p>Đang tải thông tin tài khoản...</p>
              </div>
            ) : detailError ? (
              <div className="admin-detail-error" role="alert">
                <h4>Không thể tải thông tin tài khoản</h4>

                <p>{detailError}</p>

                <button
                  type="button"
                  className="admin-detail-retry"
                  onClick={() =>
                    setDetailRefreshKey((current) => current + 1)
                  }
                >
                  Thử lại
                </button>
              </div>
            ) : selectedUser && userStatistics ? (
              <>
                <div className="admin-detail-info">
                  <h4>Thông tin tài khoản</h4>

                  <div className="admin-detail-info-grid">
                    <div>
                      <span>ID tài khoản</span>
                      <strong>#{selectedUser.id}</strong>
                    </div>

                    <div>
                      <span>Họ và tên</span>
                      <strong>{selectedUser.full_name}</strong>
                    </div>

                    <div>
                      <span>Email</span>
                      <strong>{selectedUser.email}</strong>
                    </div>

                    <div>
                      <span>Vai trò</span>
                      <strong>
                        {selectedUser.role === "admin"
                          ? "Quản trị viên"
                          : "Người dùng"}
                      </strong>
                    </div>

                    <div>
                      <span>Trạng thái</span>
                      <strong>
                        {selectedUser.is_active
                          ? "Hoạt động"
                          : "Đã khóa"}
                      </strong>
                    </div>

                    <div>
                      <span>Ngày tạo</span>
                      <strong>
                        {formatDate(selectedUser.created_at)}
                      </strong>
                    </div>
                  </div>
                </div>

                <div className="admin-detail-statistics">
                  <h4>Thống kê phân tích</h4>

                  <div className="admin-detail-stat-grid">
                    <div className="admin-detail-stat-card">
                      <span>Số lần phân tích</span>
                      <strong>
                        {userStatistics.total_analyses}
                      </strong>
                    </div>

                    <div className="admin-detail-stat-card">
                      <span>Số món nhận diện</span>
                      <strong>
                        {userStatistics.total_foods_detected}
                      </strong>
                    </div>

                    <div className="admin-detail-stat-card">
                      <span>Tổng calo phân tích</span>
                      <strong>
                        {Number(
                          userStatistics.total_calories
                        ).toLocaleString("vi-VN", {
                          maximumFractionDigits: 2,
                        })}{" "}
                        kcal
                      </strong>
                    </div>

                    <div className="admin-detail-stat-card">
                      <span>Phân tích gần nhất</span>
                      <strong>
                        {formatDate(
                          userStatistics.last_analysis_at
                        )}
                      </strong>
                    </div>
                  </div>
                </div>
              </>
            ) : (
              <p className="admin-detail-message">
                Không có dữ liệu tài khoản.
              </p>
            )}

            <div className="admin-detail-footer">
              <button
                type="button"
                onClick={() => setSelectedUserId(null)}
              >
                Đóng
              </button>
            </div>
          </div>
        </div>
      )}
    </section>
  );
}

export default AdminUsers;
