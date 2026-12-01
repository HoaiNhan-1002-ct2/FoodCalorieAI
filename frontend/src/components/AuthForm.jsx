import {
  ScanLine, Mail, LockKeyhole, UserRound,
  Eye, EyeOff, ShieldCheck, Sparkles
} from "lucide-react";
import "./AccountModern.css";

import { useState } from "react";

function AuthForm({ onLogin, onRegister }) {
  const [mode, setMode] = useState("login");
  const [showPassword, setShowPassword] = useState(false);
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const isRegister = mode === "register";

  function changeMode(nextMode) {
    setMode(nextMode);
    setShowPassword(false);
    setPassword("");
    setConfirmPassword("");
    setError("");
  }

  async function handleSubmit(event) {
    event.preventDefault();

    if (loading) return;

    if (isRegister && !fullName.trim()) {
      setError("Vui lòng nhập họ và tên.");
      return;
    }

    if (isRegister && password.length < 12) {
      setError("Mật khẩu phải có ít nhất 12 ký tự.");
      return;
    }

    if (isRegister && password !== confirmPassword) {
      setError("Mật khẩu xác nhận không khớp.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      if (isRegister) {
        await onRegister({
          full_name: fullName.trim(),
          email: email.trim().toLowerCase(),
          password,
        });

        setMode("login");
        setPassword("");
        setConfirmPassword("");
      } else {
        await onLogin({
          email: email.trim().toLowerCase(),
          password,
        });
      }
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Đã xảy ra lỗi. Vui lòng thử lại."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="auth-page modern-auth">
      <aside className="am-visual">
        <div className="am-visual-content">
          <div className="am-brand">
            <ScanLine size={26} />
            FoodCalorieAI
          </div>

          <div className="am-intro">
            <span><Sparkles size={16} /> AI NUTRITION</span>
            <h2>Hiểu bữa ăn.<br />Sống khỏe hơn.</h2>
            <p>
              Khám phá dinh dưỡng và xây dựng
              thói quen ăn uống tốt hơn mỗi ngày.
            </p>
          </div>

          <div className="am-security">
            <ShieldCheck size={22} />
            Không gian dinh dưỡng cá nhân
          </div>
        </div>
      </aside>
      <div className="auth-card">
        <div className="auth-heading">
          <div className="auth-logo"><ScanLine size={30} /></div>

          <h1>{isRegister ? "Tạo tài khoản" : "Chào mừng trở lại!"}</h1>

          <p>
            {isRegister
              ? "Tạo tài khoản để bắt đầu theo dõi dinh dưỡng."
              : "Đăng nhập để phân tích món ăn và theo dõi lịch sử."}
          </p>
        </div>

        <div className="auth-tabs">
          <button
            type="button"
            className={mode === "login" ? "active" : ""}
            onClick={() => changeMode("login")}
            disabled={loading}
          >
            Đăng nhập
          </button>

          <button
            type="button"
            className={isRegister ? "active" : ""}
            onClick={() => changeMode("register")}
            disabled={loading}
          >
            Đăng ký
          </button>
        </div>

        <form onSubmit={handleSubmit} className="auth-form">
          {isRegister && (
            <div className="auth-field">
              <label htmlFor="auth-full-name">Họ và tên</label>
              <div className="am-input-wrap">
<UserRound size={19} className="am-input-icon" />
<input
                id="auth-full-name"
                type="text"
                placeholder="Nhập họ và tên"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                autoComplete="name"
                maxLength={100}
                required
              />
</div>
            </div>
          )}

          <div className="auth-field">
            <label htmlFor="auth-email">Email</label>
            <div className="am-input-wrap">
<Mail size={19} className="am-input-icon" />
<input
              id="auth-email"
              type="email"
              placeholder="example@gmail.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              autoComplete="email"
              required
            />
</div>
          </div>

          <div className="auth-field">
            <label htmlFor="auth-password">Mật khẩu</label>
            <div className="am-input-wrap">
<LockKeyhole size={19} className="am-input-icon" />
<input
              id="auth-password"
              type={showPassword ? "text" : "password"}
              placeholder="Nhập mật khẩu"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              autoComplete={
                isRegister ? "new-password" : "current-password"
              }
              required
            />
          <button
            type="button"
            className="am-password-toggle"
            aria-label={showPassword ? "Ẩn mật khẩu" : "Hiện mật khẩu"}
            onClick={() => setShowPassword(value => !value)}
          >
            {showPassword ? <EyeOff size={19} /> : <Eye size={19} />}
          </button>

</div>
          </div>

          {isRegister && (
            <div className="auth-field">
              <label htmlFor="auth-confirm-password">
                Xác nhận mật khẩu
              </label>
              <div className="am-input-wrap">
<LockKeyhole size={19} className="am-input-icon" />
<input
                id="auth-confirm-password"
                type={showPassword ? "text" : "password"}
                placeholder="Nhập lại mật khẩu"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                autoComplete="new-password"
                required
              />
          <button
            type="button"
            className="am-password-toggle"
            aria-label={showPassword ? "Ẩn mật khẩu" : "Hiện mật khẩu"}
            onClick={() => setShowPassword(value => !value)}
          >
            {showPassword ? <EyeOff size={19} /> : <Eye size={19} />}
          </button>

</div>
            </div>
          )}

          {error && (
            <p className="auth-error" role="alert">
              {error}
            </p>
          )}

          <button
            type="submit"
            className="auth-submit"
            disabled={loading}
          >
            {loading
              ? "Đang xử lý..."
              : isRegister
                ? "Tạo tài khoản"
                : "Đăng nhập"}
          </button>
        </form>

        <p className="auth-footer">
          {isRegister
            ? "Đã có tài khoản?"
            : "Chưa có tài khoản?"}{" "}
          <button
            type="button"
            onClick={() =>
              changeMode(isRegister ? "login" : "register")
            }
            disabled={loading}
          >
            {isRegister ? "Đăng nhập" : "Đăng ký ngay"}
          </button>
        </p>
      </div>
    </main>
  );
}

export default AuthForm;
