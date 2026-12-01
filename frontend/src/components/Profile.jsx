import { useNotification } from "./useNotification";
import { useEffect, useState, useRef } from "react";
import {
  UserRound,
  Mail,
  ShieldCheck,
  LockKeyhole,
  PencilLine,
  Eye,
  EyeOff,
  Camera,
  Trash2,
  CalendarDays,
  ScanLine,
  Utensils,
  BookOpen,
  Target,
  CheckCircle2,
  Save,
  X,
  ImagePlus,
  RefreshCw,
} from "lucide-react";

import {
  updateMyProfile,
  changeMyPassword,
  uploadMyAvatar,
  getMyAvatar,
  deleteMyAvatar,
  getMyProfileStatistics,
} from "../services/api";

import "./ProfileModern.css";

function Profile({ currentUser, onProfileUpdated }) {
  const [fullName, setFullName] = useState(currentUser.full_name);

  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [showPasswords, setShowPasswords] = useState(false);

  const [savingProfile, setSavingProfile] = useState(false);
  const [savingPassword, setSavingPassword] = useState(false);
  const [savingAvatar, setSavingAvatar] = useState(false);

  const [avatarUrl, setAvatarUrl] = useState("");
  const [avatarFile, setAvatarFile] = useState(null);
  const [avatarPreview, setAvatarPreview] = useState("");
  const [confirmDelete, setConfirmDelete] = useState(false);

  const [statistics, setStatistics] = useState(null);
  const [statsError, setStatsError] = useState("");
  const [refreshKey, setRefreshKey] = useState(0);

  const [error, setError] = useState("");
  const { notify } = useNotification();

  const fileInput = useRef(null);

  const busy = savingProfile || savingPassword || savingAvatar;

  useEffect(() => {
    setFullName(currentUser.full_name);
  }, [currentUser.full_name]);

  useEffect(() => {
    const controller = new AbortController();
    let objectUrl = "";
    let cancelled = false;

    setAvatarUrl("");

    if (currentUser.avatar_path) {
      getMyAvatar(controller.signal)
        .then((blob) => {
          if (cancelled) return;

          objectUrl = URL.createObjectURL(blob);
          setAvatarUrl(objectUrl);
        })
        .catch(() => {
          if (!cancelled) setAvatarUrl("");
        });
    }

    return () => {
      cancelled = true;
      controller.abort();

      if (objectUrl) URL.revokeObjectURL(objectUrl);
    };
  }, [currentUser.id, currentUser.avatar_path]);

  useEffect(() => {
    if (!avatarFile) {
      setAvatarPreview("");
      return;
    }

    const url = URL.createObjectURL(avatarFile);
    setAvatarPreview(url);

    return () => URL.revokeObjectURL(url);
  }, [avatarFile]);

  useEffect(() => {
    let cancelled = false;

    setStatistics(null);
    setStatsError("");

    getMyProfileStatistics()
      .then((data) => {
        if (!cancelled) setStatistics(data);
      })
      .catch((err) => {
        if (!cancelled) {
          setStatsError(
            err.message || "Không thể tải thống kê."
          );
        }
      });

    return () => {
      cancelled = true;
    };
  }, [currentUser.id, refreshKey]);

  function clearMessages() {
    setError("");
  }

  function handleSelectAvatar(event) {
    const file = event.target.files?.[0];
    event.target.value = "";

    if (!file) return;

    clearMessages();

    if (!["image/jpeg", "image/png", "image/webp"].includes(file.type)) {
      setError("Chỉ hỗ trợ ảnh JPG, PNG hoặc WEBP.");
      return;
    }

    if (file.size > 5 * 1024 * 1024 || file.size === 0) {
      setError("Ảnh phải có dung lượng lớn hơn 0 và không vượt quá 5 MB.");
      return;
    }

    setAvatarFile(file);
    setConfirmDelete(false);
  }

  async function handleSaveAvatar() {
    if (!avatarFile || busy) return;

    clearMessages();
    setSavingAvatar(true);

    try {
      const updatedUser = await uploadMyAvatar(avatarFile);

      onProfileUpdated(updatedUser);
      setAvatarFile(null);
      notify("Cập nhật ảnh đại diện thành công.", "success");
    } catch (err) {
      setError(err.message || "Không thể cập nhật ảnh đại diện.");
    } finally {
      setSavingAvatar(false);
    }
  }

  async function handleDeleteAvatar() {
    if (busy) return;

    clearMessages();
    setSavingAvatar(true);

    try {
      const updatedUser = await deleteMyAvatar();

      onProfileUpdated(updatedUser);
      setAvatarFile(null);
      setAvatarUrl("");
      setConfirmDelete(false);
      notify("Đã xóa ảnh đại diện.", "success");
    } catch (err) {
      setError(err.message || "Không thể xóa ảnh đại diện.");
    } finally {
      setSavingAvatar(false);
    }
  }

  async function handleUpdateProfile(event) {
    event.preventDefault();

    if (busy) return;

    clearMessages();

    const name = fullName.trim();

    if (name.length < 2 || name.length > 100) {
      setError("Họ và tên phải có từ 2 đến 100 ký tự.");
      return;
    }

    setSavingProfile(true);

    try {
      const updatedUser = await updateMyProfile(name);

      onProfileUpdated(updatedUser);
      notify("Cập nhật thông tin cá nhân thành công.", "success");
    } catch (err) {
      setError(err.message || "Không thể cập nhật hồ sơ.");
    } finally {
      setSavingProfile(false);
    }
  }

  async function handleChangePassword(event) {
    event.preventDefault();

    if (busy) return;

    clearMessages();

    if (!currentPassword) {
      setError("Vui lòng nhập mật khẩu hiện tại.");
      return;
    }

    if (newPassword.length < 8 || newPassword.length > 128) {
      setError("Mật khẩu mới phải có từ 8 đến 128 ký tự.");
      return;
    }

    if (newPassword !== confirmPassword) {
      setError("Xác nhận mật khẩu không khớp.");
      return;
    }

    setSavingPassword(true);

    try {
      await changeMyPassword(currentPassword, newPassword);

      setCurrentPassword("");
      setNewPassword("");
      setConfirmPassword("");
      setShowPasswords(false);

      notify("Đổi mật khẩu thành công.", "success");
    } catch (err) {
      setError(err.message || "Không thể đổi mật khẩu.");
    } finally {
      setSavingPassword(false);
    }
  }

  const initials = currentUser.full_name
    ?.trim()
    .split(/\s+/)
    .slice(-2)
    .map((word) => word[0])
    .join("")
    .toUpperCase() || "U";

  const roleName = currentUser.role === "admin"
    ? "Quản trị viên"
    : "Người dùng";

  const joinedDate = currentUser.created_at
    ? new Date(currentUser.created_at).toLocaleDateString("vi-VN")
    : "Chưa xác định";

  const statItems = [
    {
      label: "Lượt phân tích",
      value: statistics?.total_analyses ?? "—",
      Icon: ScanLine,
      color: "green",
    },
    {
      label: "Món ăn nhận diện",
      value: statistics?.total_detected_foods ?? "—",
      Icon: Utensils,
      color: "orange",
    },
    {
      label: "Bữa ăn đã ghi",
      value: statistics?.total_diary_entries ?? "—",
      Icon: BookOpen,
      color: "blue",
    },
    {
      label: "Mục tiêu dinh dưỡng",
      value: statistics
        ? statistics.has_nutrition_goal
          ? "Đã thiết lập"
          : "Chưa thiết lập"
        : "—",
      Icon: Target,
      color: "purple",
    },
  ];

  return (
    <section className="pf-page">
      <div className="pf-heading">
        <div>
          <h1>Hồ sơ cá nhân</h1>
          <p>Quản lý thông tin tài khoản và hành trình dinh dưỡng.</p>
        </div>

        <span className="pf-heading-icon">
          <UserRound size={26} />
        </span>
      </div>

      <div className="pf-banner">
        <div className="pf-cover">
          <div className="pf-cover-decoration" />
          <div className="pf-cover-content">
            <ShieldCheck size={21} />
            <span>FoodCalorieAI</span>
          </div>
        </div>

        <div className="pf-identity">
          <div className="pf-avatar-wrap">
            <div className="pf-avatar">
              {avatarPreview || avatarUrl ? (
                <img
                  src={avatarPreview || avatarUrl}
                  alt="Ảnh đại diện"
                />
              ) : (
                <span>{initials}</span>
              )}
            </div>

            <button
              type="button"
              className="pf-camera"
              aria-label="Chọn ảnh đại diện"
              title="Đổi ảnh đại diện"
              disabled={busy}
              onClick={() => fileInput.current?.click()}
            >
              <Camera size={20} />
            </button>

            <input
              ref={fileInput}
              type="file"
              accept="image/jpeg,image/png,image/webp"
              hidden
              onChange={handleSelectAvatar}
            />
          </div>

          <div className="pf-user-info">
            <h2>{currentUser.full_name}</h2>

            <p>
              <Mail size={16} />
              {currentUser.email}
            </p>

            <div className="pf-tags">
              <span className="pf-tag">
                <ShieldCheck size={15} />
                {roleName}
              </span>

              <span className="pf-tag pf-status">
                <CheckCircle2 size={15} />
                {currentUser.is_active
                  ? "Đang hoạt động"
                  : "Đã bị khóa"}
              </span>
            </div>
          </div>

          <div className="pf-avatar-actions">
            <button
              type="button"
              className="pf-button pf-outline"
              disabled={busy}
              onClick={() => fileInput.current?.click()}
            >
              <ImagePlus size={17} />
              Đổi ảnh đại diện
            </button>

            {currentUser.avatar_path && (
              <button
                type="button"
                className="pf-button pf-danger"
                disabled={busy}
                onClick={() => setConfirmDelete(true)}
              >
                <Trash2 size={17} />
                Xóa ảnh
              </button>
            )}

            <small>JPG, PNG, WEBP · Tối đa 5 MB</small>
          </div>
        </div>

        {avatarFile && (
          <div className="pf-preview-actions">
            <span>Ảnh mới chưa được lưu.</span>

            <button
              type="button"
              className="pf-button pf-primary"
              disabled={busy}
              onClick={handleSaveAvatar}
            >
              <Save size={17} />
              {savingAvatar ? "Đang lưu..." : "Lưu ảnh"}
            </button>

            <button
              type="button"
              className="pf-button pf-outline"
              disabled={busy}
              onClick={() => setAvatarFile(null)}
            >
              <X size={17} />
              Hủy
            </button>
          </div>
        )}

        {confirmDelete && (
          <div className="pf-preview-actions">
            <span>Bạn có muốn xóa ảnh đại diện hiện tại?</span>

            <button
              type="button"
              className="pf-button pf-danger"
              disabled={busy}
              onClick={handleDeleteAvatar}
            >
              Xác nhận xóa
            </button>

            <button
              type="button"
              className="pf-button pf-outline"
              disabled={busy}
              onClick={() => setConfirmDelete(false)}
            >
              Hủy
            </button>
          </div>
        )}
      </div>

      {error && (
        <div className="pf-message error" role="alert">
          {error}
        </div>
      )}

      <div className="pf-section-heading">
        <div>
          <h2>Hoạt động của bạn</h2>
          <p>Theo dõi hành trình sử dụng FoodCalorieAI.</p>
        </div>

        <button
          type="button"
          className="pf-button pf-outline"
          onClick={() => setRefreshKey((key) => key + 1)}
        >
          <RefreshCw size={17} />
          Làm mới
        </button>
      </div>

      {statsError && (
        <div className="pf-message error" role="alert">
          {statsError}
        </div>
      )}

      <div className="pf-stats">
        {statItems.map(({ label, value, Icon, color }) => (
          <article className="pf-stat" key={label}>
            <div className={`pf-stat-icon ${color}`}>
              <Icon size={24} />
            </div>

            <strong>{value}</strong>
            <span>{label}</span>
          </article>
        ))}
      </div>

      <div className="pf-settings-grid">
        <form
          className="pf-card"
          onSubmit={handleUpdateProfile}
        >
          <div className="pf-card-heading">
            <div className="pf-card-icon">
              <PencilLine size={24} />
            </div>
            <div>
              <h2>Thông tin cá nhân</h2>
              <p>Cập nhật thông tin tài khoản của bạn.</p>
            </div>
          </div>

          <label className="pf-field">
            <span>Họ và tên</span>
            <div className="pf-input">
              <UserRound size={19} />
              <input
                value={fullName}
                onChange={(event) => setFullName(event.target.value)}
                required
                minLength={2}
                maxLength={100}
                autoComplete="name"
              />
            </div>
          </label>

          <label className="pf-field">
            <span>Địa chỉ email</span>
            <div className="pf-input readonly">
              <Mail size={19} />
              <input value={currentUser.email} readOnly />
              <LockKeyhole size={16} />
            </div>
            <small>Email đăng nhập không thể thay đổi tại đây.</small>
          </label>

          <div className="pf-joined">
            <CalendarDays size={22} />
            <div>
              <small>Ngày tham gia</small>
              <strong>{joinedDate}</strong>
            </div>
          </div>

          <button
            type="submit"
            className="pf-button pf-primary"
            disabled={busy}
          >
            <Save size={18} />
            {savingProfile ? "Đang lưu..." : "Lưu thay đổi"}
          </button>
        </form>

        <form
          className="pf-card"
          onSubmit={handleChangePassword}
        >
          <div className="pf-card-heading">
            <div className="pf-card-icon">
              <ShieldCheck size={24} />
            </div>

            <div>
              <h2>Bảo mật tài khoản</h2>
              <p>Bảo vệ tài khoản bằng mật khẩu an toàn.</p>
            </div>
          </div>

          {[
            ["Mật khẩu hiện tại", currentPassword, setCurrentPassword, "current-password"],
            ["Mật khẩu mới", newPassword, setNewPassword, "new-password"],
            ["Xác nhận mật khẩu mới", confirmPassword, setConfirmPassword, "new-password"],
          ].map(([label, value, setter, autoComplete]) => (
            <label className="pf-field" key={label}>
              <span>{label}</span>

              <div className="pf-input">
                <LockKeyhole size={19} />

                <input
                  type={showPasswords ? "text" : "password"}
                  value={value}
                  onChange={(event) => setter(event.target.value)}
                  placeholder={label}
                  autoComplete={autoComplete}
                  required
                />

                <button
                  type="button"
                  className="pf-eye"
                  aria-label={showPasswords ? "Ẩn mật khẩu" : "Hiện mật khẩu"}
                  onClick={() => setShowPasswords((value) => !value)}
                >
                  {showPasswords
                    ? <EyeOff size={19} />
                    : <Eye size={19} />}
                </button>
              </div>
            </label>
          ))}

          <div className="pf-password-note">
            <ShieldCheck size={18} />
            Mật khẩu mới phải có ít nhất 8 ký tự.
          </div>

          <button
            type="submit"
            className="pf-button pf-primary"
            disabled={busy}
          >
            <LockKeyhole size={18} />
            {savingPassword ? "Đang cập nhật..." : "Đổi mật khẩu"}
          </button>
        </form>
      </div>

      <div className="pf-footer">
        <ShieldCheck size={19} />
        Thông tin cá nhân của bạn được bảo vệ bằng cơ chế xác thực tài khoản.
      </div>
    </section>
  );
}

export default Profile;
