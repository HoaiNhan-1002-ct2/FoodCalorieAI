
import { useEffect, useState } from "react";

import Sidebar from "./components/Sidebar";
import Header from "./components/Header";
import Home from "./components/Home";
import AuthForm from "./components/AuthForm";
import AnalysisHistory from "./components/AnalysisHistory";
import NutritionDiary from "./components/NutritionDiary";
import NutritionGoals from "./components/NutritionGoals";
import AdminDashboard from "./components/AdminDashboard";
import Profile from "./components/Profile";

import ImageUpload from "./components/ImageUpload";
import NutritionResult from "./components/NutritionResult";
import { useNotification } from "./components/NotificationProvider";

import {
  analyzeFood,
  getAccessToken,
  getCurrentUser,
  loginUser,
  registerUser,
  logoutUser,
} from "./services/api";

import "./App.css";

function App() {
  // ==========================================
  // QUẢN LÝ TRẠNG THÁI
  // ==========================================

  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [currentUser, setCurrentUser] = useState(null);
  const [checkingAuth, setCheckingAuth] = useState(true);
  const [activePage, setActivePage] = useState("home");
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const { notify } = useNotification();

  useEffect(() => {
    let cancelled = false;

    async function restoreSession() {
      if (!getAccessToken()) {
        setCheckingAuth(false);
        return;
      }

      try {
        const user = await getCurrentUser();

        if (!cancelled) {
          setCurrentUser(user);
        }
      } catch (error) {
        if (!cancelled) {
          console.error("Không thể khôi phục phiên:", error);
        }
      } finally {
        if (!cancelled) {
          setCheckingAuth(false);
        }
      }
    }

    restoreSession();

    return () => {
      cancelled = true;
    };
  }, []);

  // ==========================================
  // TẠO URL XEM TRƯỚC ẢNH
  // ==========================================

  useEffect(() => {
    if (!file) {
      setPreview("");
      return;
    }

    const url = URL.createObjectURL(file);
    setPreview(url);

    return () => {
      URL.revokeObjectURL(url);
    };
  }, [file]);

  // ==========================================
  // XỬ LÝ CHỌN ẢNH
  // ==========================================

  function handleFileChange(event) {
    const selected = event.target.files?.[0];

    setResult(null);
    setError("");

    if (!selected) {
      setFile(null);
      return;
    }

    const allowedTypes = [
      "image/jpeg",
      "image/png",
      "image/webp",
    ];

    if (!allowedTypes.includes(selected.type)) {
      setFile(null);
      setError("Chỉ hỗ trợ ảnh JPG, PNG hoặc WEBP.");
      return;
    }

    if (selected.size > 10 * 1024 * 1024) {
      setFile(null);
      setError(
        "Kích thước ảnh không được vượt quá 10 MB."
      );
      return;
    }

    setFile(selected);
  }


  // ==========================================
  // NHẬN ẢNH CHỤP TỪ CAMERA
  // ==========================================

  function handleCapture(capturedFile) {
    setFile(capturedFile);
    setResult(null);
    setError("");
  }

  // ==========================================
  // PHÂN TÍCH MÓN ĂN
  // ==========================================

  async function handleAnalyze() {
    if (!file || loading) return;

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const data = await analyzeFood(file);

      setResult(data);

      if (data.saved_to_history && data.analysis_id) {
        notify(
          "Phân tích thành công! Kết quả đã được lưu vào lịch sử.",
          "success"
        );
      } else {
        notify(
          "Phân tích thành công!",
          "success"
        );
      }
    } catch (err) {
      const message =
        err instanceof Error
          ? err.message
          : "Đã xảy ra lỗi khi phân tích ảnh.";

      setError(message);
      notify(message, "error");
    } finally {
      setLoading(false);
    }
  }

  async function handleLogin({ email, password }) {
    const data = await loginUser(email, password);
    setCurrentUser(data.user);
    setActivePage("home");
    setSidebarOpen(false);
  }

  async function handleRegister({ full_name, email, password }) {
    await registerUser(full_name, email, password);
  }

  function handleLogout() {
    logoutUser();
    setCurrentUser(null);
    setActivePage("home");
    setSidebarOpen(false);
    setFile(null);
    setResult(null);
    setError("");
  }

  function handleNavigate(page) {
    if (page) {
      setActivePage(page);
    }

    setSidebarOpen(false);
  }

  // ==========================================
  // GIAO DIỆN
  // ==========================================

  if (checkingAuth) {
    return (
      <div className="app">
        <Header />
        <main className="auth-page">
          <p>Đang kiểm tra phiên đăng nhập...</p>
        </main>
      </div>
    );
  }

  if (!currentUser) {
    return (
      <div className="app">
        <Header />
        <AuthForm
          onLogin={handleLogin}
          onRegister={handleRegister}
        />
      </div>
    );
  }

  return (
    <div className="app">
      <Header
        showMenu
        onMenuClick={() =>
          setSidebarOpen((current) => !current)
        }
      />

      <Sidebar
        isOpen={sidebarOpen}
        activePage={activePage}
        onNavigate={handleNavigate}
        onLogout={handleLogout}
        isAdmin={currentUser?.role === "admin"}
      />

      <div className="container user-toolbar">
        <span>
          Xin chào, <strong>{currentUser.full_name}</strong>
          {" · "}
          {currentUser.role === "admin" ? "Quản trị viên" : "Người dùng"}
        </span>
      </div>

        <main className="container">

          {activePage === "profile" && (
            <Profile
              currentUser={currentUser}
              onProfileUpdated={setCurrentUser}
            />
          )}

          {activePage === "home" && (
            <Home onStart={() =>  handleNavigate("analyze")} />
          )}

          {activePage === "analyze" && (
            <>
              <div className="page-actions">
                <button
                  type="button"
                  className="page-navigation-button"
                  onClick={() => handleNavigate("history")}
                >
                  Xem lịch sử phân tích →
                </button>
              </div>
        <section className="hero">

          <h1>
            Khám phá dinh dưỡng
            <br />
            <span>trong từng bữa ăn</span>
          </h1>

          <p>
            Tải ảnh món ăn lên để AI nhận diện thực phẩm,
            ước lượng khối lượng và tính toán dinh dưỡng.
          </p>
        </section>

        <div className="main-grid">
          <ImageUpload
            file={file}
            preview={preview}
            result={result}
            loading={loading}
            error={error}
            onFileChange={handleFileChange}
            onCapture={handleCapture}
            onAnalyze={handleAnalyze}
          />

          <NutritionResult result={result} />
        </div>
          </>
        )}

        {activePage === "history" && (
          <AnalysisHistory />
        )}

        {activePage === "goals" && (
          <NutritionGoals />
        )}

        {activePage === "diary" && (
          <NutritionDiary />
        )}

        {activePage === "admin" &&
          currentUser?.role === "admin" && (
            <AdminDashboard />
          )}

        <footer className="footer">
          FoodCalorieAI · Hệ thống nhận diện món ăn
          và ước lượng dinh dưỡng bằng trí tuệ
          nhân tạo
        </footer>
      </main>
    </div>
  );
}

export default App;
