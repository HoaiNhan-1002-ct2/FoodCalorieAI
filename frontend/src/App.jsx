import { lazy, Suspense, useEffect, useState } from "react";

import Sidebar from "./components/Sidebar";
import Header from "./components/Header";
import Home from "./components/Home";
import AuthForm from "./components/AuthForm";
const AnalysisHistory = lazy(() => import("./components/AnalysisHistory"));
const NutritionDiary = lazy(() => import("./components/NutritionDiary"));
const NutritionGoals = lazy(() => import("./components/NutritionGoals"));
const AdminDashboard = lazy(() => import("./components/AdminDashboard"));
const Profile = lazy(() => import("./components/Profile"));

import ImageUpload from "./components/ImageUpload";
import NutritionResult from "./components/NutritionResult";
import { useNotification } from "./components/useNotification";

import {
  analyzeFood,
  getAccessToken,
  getCurrentUser,
  loginUser,
  registerUser,
  logoutUser,
} from "./services/api";

import "./App.css";
import "./ModernTheme.css";
import "./components/AnalysisModern.css";
import { ScanLine, History } from "lucide-react";

const NAVIGATION_KEY = "foodcalorieai_navigation";

const VALID_PAGES = [
  "home",
  "analyze",
  "history",
  "diary",
  "goals",
  "profile",
  "admin",
];

function readNavigation() {
  try {
    const saved = JSON.parse(
      sessionStorage.getItem(NAVIGATION_KEY) || "null"
    );

    if (
      saved &&
      VALID_PAGES.includes(saved.page) &&
      Array.isArray(saved.history)
    ) {
      return {
        page: saved.page,
        history: saved.history
          .filter((page) => VALID_PAGES.includes(page))
          .slice(-50),
      };
    }
  } catch {
    // Khôi phục mặc định nếu dữ liệu không hợp lệ.
  }

  return {
    page: "home",
    history: [],
  };
}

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
  const [navigation, setNavigation] = useState(readNavigation);
  const activePage =
    navigation.page === "admin" &&
    currentUser?.role !== "admin"
      ? "home"
      : navigation.page;
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const { notify } = useNotification();

  useEffect(() => {
    if (checkingAuth) return;

    if (!currentUser) {
      sessionStorage.removeItem(NAVIGATION_KEY);
      return;
    }

    sessionStorage.setItem(
      NAVIGATION_KEY,
      JSON.stringify({
        page: activePage,
        history: navigation.history.filter(
          (page) =>
            page !== "admin" ||
            currentUser.role === "admin"
        ),
      })
    );
  }, [
    activePage,
    navigation.history,
    currentUser,
    checkingAuth,
  ]);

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

      if (data.nutrition_status === "no_food_detected") {
        // Thông báo tại khung kết quả, không báo thành công.
      } else if (data.nutrition_status === "nutrition_unavailable") {
        // Hiển thị dữ liệu thiếu tại khung kết quả.
      } else if (data.saved_to_history && data.analysis_id) {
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
    setNavigation({
      page: "home",
      history: [],
    });

    sessionStorage.removeItem(NAVIGATION_KEY);
    setSidebarOpen(false);
  }

  async function handleRegister({ full_name, email, password }) {
    await registerUser(full_name, email, password);
  }

  function handleLogout() {
    logoutUser();
    setCurrentUser(null);
    setNavigation({
      page: "home",
      history: [],
    });

    sessionStorage.removeItem(NAVIGATION_KEY);
    setSidebarOpen(false);
    setFile(null);
    setResult(null);
    setError("");
  }

  function handleNavigate(page) {
    if (!page) {
      setSidebarOpen(false);
      return;
    }

    if (!VALID_PAGES.includes(page)) return;

    if (
      page === "admin" &&
      currentUser?.role !== "admin"
    ) {
      return;
    }

    setNavigation((previous) => {
      if (page === previous.page) {
        return previous;
      }

      return {
        page,
        history: [
          ...previous.history,
          activePage,
        ].slice(-50),
      };
    });

    setSidebarOpen(false);

    window.scrollTo({
      top: 0,
      behavior: "instant",
    });
  }

  function handleGoBack() {
    setNavigation((previous) => {
      const history = previous.history.filter(
        (page) =>
          page !== "admin" ||
          currentUser?.role === "admin"
      );

      const previousPage = history.pop() || "home";

      return {
        page: previousPage,
        history,
      };
    });

    setSidebarOpen(false);

    window.scrollTo({
      top: 0,
      behavior: "instant",
    });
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
        showBack={
          activePage !== "home" ||
          navigation.history.length > 0
        }
        onBackClick={handleGoBack}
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
        <Suspense fallback={
          <div className="nutrition-diary-state" role="status"
            style={{ padding: "40px", textAlign: "center" }}>
            Đang tải trang...
          </div>
        }>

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
            <div className="am-page">
              <section className="am-hero">
                <div><span className="am-kicker"><ScanLine size={18}/> AI FOOD ANALYSIS</span>
                <h1>Phân tích món ăn bằng AI</h1>
                <p>Hiểu rõ dinh dưỡng trong từng bữa ăn chỉ từ một hình ảnh.</p></div>
                <button type="button" onClick={() => handleNavigate("history")}><History size={19}/> Lịch sử phân tích</button>
              </section>
              <div className="main-grid">
                <ImageUpload file={file} preview={preview} result={result} loading={loading} error={error} onFileChange={handleFileChange} onCapture={handleCapture} onAnalyze={handleAnalyze}/>
                <NutritionResult result={result} loading={loading} />
              </div>
            </div>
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

        </Suspense>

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
