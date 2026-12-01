
const API_URL = (import.meta.env.VITE_API_URL || "http://127.0.0.1:8000").replace(/\/+$/, "");

const TOKEN_KEY = "foodcalorieai_access_token";

/**
 * Lấy token đăng nhập.
 */
export function getAccessToken() {
  return sessionStorage.getItem(TOKEN_KEY);
}

/**
 * Lưu token sau khi đăng nhập thành công.
 */
export function saveAccessToken(token) {
  sessionStorage.setItem(TOKEN_KEY, token);
}

/**
 * Xóa token khi đăng xuất.
 */
export function removeAccessToken() {
  sessionStorage.removeItem(TOKEN_KEY);
}

/**
 * Kiểm tra người dùng có token hay không.
 */
export function isAuthenticated() {
  return Boolean(getAccessToken());
}

/**
 * Gửi ảnh món ăn đến Backend để:
 * - Nhận diện món ăn bằng YOLO11n
 * - Ước lượng khối lượng bằng EfficientNet-B0
 * - Tính thành phần dinh dưỡng
 *
 * @param {File} file - Ảnh món ăn
 * @param {number|null} grams - Khối lượng nhập thủ công
 * @returns {Promise<Object>} Kết quả phân tích
 */
export async function analyzeFood(file, grams = null) {
  const formData = new FormData();
  formData.append("file", file);

  const url = new URL(`${API_URL}/api/predict-nutrition`);

  if (grams !== null && grams !== undefined) {
    const weight = Number(grams);

    if (!Number.isFinite(weight) || weight <= 0) {
      throw new Error("Khối lượng phải lớn hơn 0 gram.");
    }

    url.searchParams.set("grams", String(weight));
  }

  let response;

  try {
    const token = getAccessToken();

    if (!token) {
      throw new Error("Bạn cần đăng nhập trước khi phân tích món ăn.");
    }

    response = await fetch(url.toString(), {
      method: "POST",
      headers: {
        Authorization: `Bearer ${token}`,
      },
      body: formData,
    });
  } catch (error) {
    if (error.message === "Bạn cần đăng nhập trước khi phân tích món ăn.") {
      throw error;
    }

    throw new Error(
      "Không kết nối được Backend. Hãy kiểm tra FastAPI ở cổng 8000."
    );
  }

  let data;

  try {
    data = await response.json();
  } catch {
    throw new Error("Backend trả về dữ liệu không hợp lệ.");
  }

  if (!response.ok) {
    const message =
      typeof data.detail === "string"
        ? data.detail
        : "Không thể phân tích ảnh.";

    throw new Error(message);
  }

  return data;
}

/**
 * Kiểm tra trạng thái Backend.
 */
export async function checkBackendHealth() {
  const response = await fetch(`${API_URL}/api/health`);

  if (!response.ok) {
    throw new Error("Backend không hoạt động.");
  }

  return response.json();
}

/**
 * Lấy danh sách các lớp món ăn YOLO hỗ trợ.
 */
export async function getFoodClasses() {
  const response = await fetch(`${API_URL}/api/classes`);

  if (!response.ok) {
    throw new Error("Không thể lấy danh sách món ăn.");
  }

  return response.json();
}

/**
 * Xử lý phản hồi JSON từ Backend.
 */
async function parseAuthResponse(response) {
  let data;

  try {
    data = await response.json();
  } catch {
    throw new Error("Backend trả về dữ liệu không hợp lệ.");
  }

  if (!response.ok) {
    throw new Error(
      typeof data.detail === "string"
        ? data.detail
        : "Yêu cầu không thành công."
    );
  }

  return data;
}

/**
 * Đăng ký tài khoản User.
 */
export async function registerUser(fullName, email, password) {
  let response;

  try {
    response = await fetch(`${API_URL}/api/auth/register`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        full_name: fullName,
        email,
        password,
      }),
    });
  } catch {
    throw new Error("Không thể kết nối đến Backend.");
  }

  return parseAuthResponse(response);
}

/**
 * Đăng nhập và lưu JWT.
 */
export async function loginUser(email, password) {
  let response;

  try {
    response = await fetch(`${API_URL}/api/auth/login`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        email,
        password,
      }),
    });
  } catch {
    throw new Error("Không thể kết nối đến Backend.");
  }

  const data = await parseAuthResponse(response);

  if (!data.access_token) {
    throw new Error("Backend không trả về access token.");
  }

  saveAccessToken(data.access_token);

  return data;
}

/**
 * Lấy thông tin tài khoản đang đăng nhập.
 */
export async function getCurrentUser() {
  const token = getAccessToken();

  if (!token) {
    throw new Error("Bạn chưa đăng nhập.");
  }

  let response;

  try {
    response = await fetch(`${API_URL}/api/auth/me`, {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });
  } catch {
    throw new Error("Không thể kết nối đến Backend.");
  }

  if (response.status === 401) {
    removeAccessToken();
    throw new Error("Phiên đăng nhập đã hết hạn. Vui lòng đăng nhập lại.");
  }

  return parseAuthResponse(response);
}

/**
 * Đăng xuất khỏi frontend.
 */
export function logoutUser() {
  removeAccessToken();
}


/**
 * Gửi yêu cầu đến API cần đăng nhập.
 */
async function authenticatedRequest(path, options = {}) {
  const token = getAccessToken();

  if (!token) {
    throw new Error("Bạn cần đăng nhập để sử dụng chức năng này.");
  }

  let response;

  try {
    response = await fetch(`${API_URL}${path}`, {
      ...options,
      headers: {
        ...options.headers,
        Authorization: `Bearer ${token}`,
      },
    });
  } catch {
    throw new Error("Không thể kết nối đến Backend.");
  }

  if (response.status === 401) {
    removeAccessToken();
    throw new Error(
      "Phiên đăng nhập đã hết hạn. Vui lòng đăng nhập lại."
    );
  }

  if (response.status === 204) {
    return null;
  }

  let data;

  try {
    data = await response.json();
  } catch {
    throw new Error("Backend trả về dữ liệu không hợp lệ.");
  }

  if (!response.ok) {
    throw new Error(
      typeof data.detail === "string"
        ? data.detail
        : "Yêu cầu không thành công."
    );
  }

  return data;
}

/**
 * Lấy danh sách lịch sử phân tích.
 */
export async function getAnalysisHistory(limit = 20, offset = 0) {
  const params = new URLSearchParams({
    limit: String(limit),
    offset: String(offset),
  });

  return authenticatedRequest(`/api/history?${params}`);
}

/**
 * Lấy chi tiết một lần phân tích.
 */
export async function getAnalysisDetail(analysisId) {
  return authenticatedRequest(
    `/api/history/${encodeURIComponent(analysisId)}`
  );
}

/**
 * Xóa một lần phân tích khỏi lịch sử.
 */
export async function deleteAnalysisHistory(analysisId) {
  return authenticatedRequest(
    `/api/history/${encodeURIComponent(analysisId)}`,
    {
      method: "DELETE",
    }
  );
}


/**
 * ADMIN - Lấy danh sách tài khoản người dùng.
 * Chỉ tài khoản có quyền admin mới được truy cập.
 */
export async function getAdminUsers(filters = {}) {
  const params = new URLSearchParams();

  const search = filters.search?.trim();

  if (search) {
    params.set("search", search);
  }

  if (filters.role === "user" || filters.role === "admin") {
    params.set("role", filters.role);
  }

  if (typeof filters.is_active === "boolean") {
    params.set("is_active", String(filters.is_active));
  }

  const query = params.toString();

  const path = query
    ? `/api/admin/users?${query}`
    : "/api/admin/users";

  return authenticatedRequest(path);
}

/**
 * ADMIN - Khóa hoặc mở khóa tài khoản User.
 *
 * @param {number} userId - ID tài khoản
 * @param {boolean} isActive - true: mở khóa, false: khóa
 */
export async function updateAdminUserStatus(userId, isActive) {
  if (!Number.isInteger(userId) || userId <= 0) {
    throw new Error("ID tài khoản không hợp lệ.");
  }

  if (typeof isActive !== "boolean") {
    throw new Error("Trạng thái tài khoản không hợp lệ.");
  }

  return authenticatedRequest(
    `/api/admin/users/${userId}/status`,
    {
      method: "PATCH",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        is_active: isActive,
      }),
    }
  );
}

/**
 * ADMIN - Lấy thông tin chi tiết tài khoản.
 *
 * @param {number} userId - ID tài khoản
 */
export async function getAdminUserDetail(userId) {
  if (!Number.isInteger(userId) || userId <= 0) {
    throw new Error("ID tài khoản không hợp lệ.");
  }

  return authenticatedRequest(
    `/api/admin/users/${userId}`
  );
}

/**
 * ADMIN - Lấy thống kê phân tích của tài khoản.
 *
 * @param {number} userId - ID tài khoản
 */
export async function getAdminUserStatistics(userId) {
  if (!Number.isInteger(userId) || userId <= 0) {
    throw new Error("ID tài khoản không hợp lệ.");
  }

  return authenticatedRequest(
    `/api/admin/users/${userId}/statistics`
  );
}

export async function calculateMultipleNutrition(foods) {
  if (!Array.isArray(foods) || foods.length === 0) {
    throw new Error("Danh sách món ăn không hợp lệ.");
  }

  return authenticatedRequest(
    "/api/nutrition/calculate-multiple",
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        foods: foods.map((food) => ({
          food_name: food.name,
          grams: Number(food.grams),
        })),
      }),
    }
  );
}


export async function updateAnalysisPortions(
  analysisId,
  foods
) {
  if (!analysisId) {
    throw new Error("Không tìm thấy ID lịch sử phân tích.");
  }

  return authenticatedRequest(
    `/api/history/${encodeURIComponent(analysisId)}/portions`,
    {
      method: "PATCH",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        foods: foods.map((food) => ({
          food_id: food.food_id,
          grams: Number(food.grams),
        })),
      }),
    }
  );
}


/**
 * Cap nhat ho ten nguoi dung.
 */
export async function updateMyProfile(fullName) {
  const name = fullName.trim();

  if (name.length < 2 || name.length > 100) {
    throw new Error("Họ và tên phải có từ 2 đến 100 ký tự.");
  }

  return authenticatedRequest("/api/auth/me", {
    method: "PATCH",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      full_name: name,
    }),
  });
}

/**
 * Doi mat khau nguoi dung.
 */
export async function changeMyPassword(
  currentPassword,
  newPassword
) {
  if (!currentPassword) {
    throw new Error("Vui lòng nhập mật khẩu hiện tại.");
  }

  if (newPassword.length < 8 || newPassword.length > 128) {
    throw new Error("Mật khẩu mới phải có từ 8 đến 128 ký tự.");
  }

  return authenticatedRequest("/api/auth/change-password", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      current_password: currentPassword,
      new_password: newPassword,
    }),
  });
}

// Lấy danh sách bữa ăn theo ngày
export async function getNutritionDiary(mealDate) {
  if (!mealDate) {
    throw new Error("Vui lòng chọn ngày cần xem.");
  }

  const params = new URLSearchParams({
    meal_date: mealDate,
  });

  return authenticatedRequest(
    `/api/diary?${params.toString()}`
  );
}

// Lấy tổng dinh dưỡng trong ngày
export async function getNutritionDiarySummary(mealDate) {
  if (!mealDate) {
    throw new Error("Vui lòng chọn ngày cần xem.");
  }

  const params = new URLSearchParams({
    meal_date: mealDate,
  });

  return authenticatedRequest(
    `/api/diary/summary?${params.toString()}`
  );
}

// Lấy chi tiết một bữa ăn
export async function getNutritionDiaryDetail(entryId) {
  return authenticatedRequest(
    `/api/diary/${encodeURIComponent(entryId)}`
  );
}

// Thêm bữa ăn vào nhật ký
export async function createNutritionDiaryEntry(data) {
  return authenticatedRequest("/api/diary", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(data),
  });
}

// Chỉnh sửa bữa ăn
export async function updateNutritionDiaryEntry(
  entryId,
  data
) {
  return authenticatedRequest(
    `/api/diary/${encodeURIComponent(entryId)}`,
    {
      method: "PATCH",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(data),
    }
  );
}

// Xóa bữa ăn
export async function deleteNutritionDiaryEntry(entryId) {
  return authenticatedRequest(
    `/api/diary/${encodeURIComponent(entryId)}`,
    {
      method: "DELETE",
    }
  );
}


export async function searchFoodNames(query = "") {
  const keyword = String(query ?? "").trim();

  const params = new URLSearchParams({
    q: keyword,
  });

  return authenticatedRequest(
    `/api/foods/search?${params.toString()}`
  );
}


// ============================================
// NUTRITION GOALS
// ============================================

export async function getNutritionGoal() {
  return authenticatedRequest("/api/goals");
}

export async function saveNutritionGoal(data) {
  return authenticatedRequest("/api/goals", {
    method: "PUT",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(data),
  });
}

export async function getNutritionGoalProgress(mealDate) {
  const params = new URLSearchParams();

  if (mealDate) {
    params.set("meal_date", mealDate);
  }

  return authenticatedRequest(
    `/api/goals/progress?${params.toString()}`
  );
}


// ============================================
// ADMIN STATISTICS
// ============================================

export async function getAdminDashboard(days = 7) {
  const params = new URLSearchParams({
    days: String(days),
  });

  return authenticatedRequest(
    `/api/admin/dashboard?${params.toString()}`
  );
}

export async function getAdminGoals({
  search = "",
  page = 1,
  pageSize = 10,
} = {}) {
  const params = new URLSearchParams({
    page: String(page),
    page_size: String(pageSize),
  });

  if (search.trim()) {
    params.set("search", search.trim());
  }

  return authenticatedRequest(
    `/api/admin/goals?${params.toString()}`
  );
}

export async function getAdminGoalDetail(userId, mealDate) {
  const params = new URLSearchParams();

  if (mealDate) {
    params.set("meal_date", mealDate);
  }

  return authenticatedRequest(
    `/api/admin/goals/${encodeURIComponent(userId)}?${params.toString()}`
  );
}

// ============================================
// PERSONAL PROFILE
// ============================================

export async function uploadMyAvatar(file) {
  const allowedTypes = [
    "image/jpeg",
    "image/png",
    "image/webp",
  ];

  if (!file || !allowedTypes.includes(file.type)) {
    throw new Error("Chỉ hỗ trợ ảnh JPG, PNG hoặc WEBP.");
  }

  if (file.size > 5 * 1024 * 1024) {
    throw new Error("Ảnh đại diện không được vượt quá 5 MB.");
  }

  const formData = new FormData();
  formData.append("file", file);

  return authenticatedRequest("/api/auth/me/avatar", {
    method: "POST",
    body: formData,
  });
}

export async function getMyAvatar(signal) {
  const token = getAccessToken();

  if (!token) {
    throw new Error("Bạn chưa đăng nhập.");
  }

  const response = await fetch(
    `${API_URL}/api/auth/me/avatar`,
    {
      headers: {
        Authorization: `Bearer ${token}`,
      },
      cache: "no-store",
      signal,
    }
  );

  if (!response.ok) {
    throw new Error("Không thể tải ảnh đại diện.");
  }

  return response.blob();
}

export async function deleteMyAvatar() {
  return authenticatedRequest("/api/auth/me/avatar", {
    method: "DELETE",
  });
}

export async function getMyProfileStatistics() {
  return authenticatedRequest("/api/auth/me/statistics");
}
