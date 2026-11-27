
import { useEffect, useState } from "react";
import {
  updateMyProfile,
  changeMyPassword,
} from "../services/api";

function Profile({ currentUser, onProfileUpdated }) {
  const [fullName, setFullName] = useState(
    currentUser.full_name
  );

  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");

  const [savingProfile, setSavingProfile] = useState(false);
  const [savingPassword, setSavingPassword] = useState(false);

  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    setFullName(currentUser.full_name);
  }, [currentUser.full_name]);

  async function handleUpdateProfile(event) {
    event.preventDefault();

    setMessage("");
    setError("");

    const name = fullName.trim();

    if (name.length < 2 || name.length > 100) {
      setError("Họ và tên phải có từ 2 đến 100 ký tự.");
      return;
    }

    setSavingProfile(true);

    try {
      const updatedUser = await updateMyProfile(name);

      onProfileUpdated(updatedUser);
      setMessage("Cập nhật hồ sơ thành công.");
    } catch (err) {
      setError(err.message || "Không thể cập nhật hồ sơ.");
    } finally {
      setSavingProfile(false);
    }
  }

  async function handleChangePassword(event) {
    event.preventDefault();

    setMessage("");
    setError("");

    if (newPassword.length < 8) {
      setError("Mật khẩu mới phải có ít nhất 8 ký tự.");
      return;
    }

    if (newPassword !== confirmPassword) {
      setError("Xác nhận mật khẩu không khớp.");
      return;
    }

    setSavingPassword(true);

    try {
      await changeMyPassword(
        currentPassword,
        newPassword
      );

      setCurrentPassword("");
      setNewPassword("");
      setConfirmPassword("");

      setMessage("Đổi mật khẩu thành công.");
    } catch (err) {
      setError(err.message || "Không thể đổi mật khẩu.");
    } finally {
      setSavingPassword(false);
    }
  }

  return (
    <section className="panel profile-page">
      <h2>Hồ sơ cá nhân</h2>
      <p>Quản lý thông tin tài khoản FoodCalorieAI</p>

      {message && (
        <div className="profile-message profile-success" role="status">
          {message}
        </div>
      )}

      {error && (
        <div className="profile-message profile-error" role="alert">
          {error}
        </div>
      )}

      <div className="profile-info">
        <p>
          <strong>Email:</strong> {currentUser.email}
        </p>

        <p>
          <strong>Vai trò:</strong>{" "}
          {currentUser.role === "admin"
            ? "Quản trị viên"
            : "Người dùng"}
        </p>
      </div>

      <form
        onSubmit={handleUpdateProfile}
        className="profile-form"
      >
        <h3>Chỉnh sửa thông tin cá nhân</h3>

        <label htmlFor="profile-full-name">
          Họ và tên
        </label>

        <input
          id="profile-full-name"
          type="text"
          value={fullName}
          onChange={(event) =>
            setFullName(event.target.value)
          }
          minLength={2}
          maxLength={100}
          required
        />

        <button
          type="submit"
          disabled={savingProfile}
        >
          {savingProfile
            ? "Đang lưu..."
            : "Lưu thay đổi"}
        </button>
      </form>

      <form
        onSubmit={handleChangePassword}
        className="profile-form"
      >
        <h3>Đổi mật khẩu</h3>

        <label htmlFor="current-password">
          Mật khẩu hiện tại
        </label>

        <input
          id="current-password"
          type="password"
          value={currentPassword}
          onChange={(event) =>
            setCurrentPassword(event.target.value)
          }
          autoComplete="current-password"
          required
        />

        <label htmlFor="new-password">
          Mật khẩu mới
        </label>

        <input
          id="new-password"
          type="password"
          value={newPassword}
          onChange={(event) =>
            setNewPassword(event.target.value)
          }
          autoComplete="new-password"
          minLength={8}
          maxLength={128}
          required
        />

        <label htmlFor="confirm-password">
          Xác nhận mật khẩu mới
        </label>

        <input
          id="confirm-password"
          type="password"
          value={confirmPassword}
          onChange={(event) =>
            setConfirmPassword(event.target.value)
          }
          autoComplete="new-password"
          required
        />

        <button
          type="submit"
          disabled={savingPassword}
        >
          {savingPassword
            ? "Đang xử lý..."
            : "Đổi mật khẩu"}
        </button>
      </form>
    </section>
  );
}

export default Profile;
