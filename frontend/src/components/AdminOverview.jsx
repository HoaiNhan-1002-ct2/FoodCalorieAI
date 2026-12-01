import { useEffect, useState } from "react";
import {
  Users, UserCheck, Lock, ScanLine,
  Utensils, BookOpen, Target, ShieldCheck,
  RefreshCw,
} from "lucide-react";
import {
  ResponsiveContainer,
  AreaChart, Area, XAxis, YAxis,
  CartesianGrid, Tooltip, Legend,
  BarChart, Bar, PieChart, Pie, Cell,
} from "recharts";
import { getAdminDashboard } from "../services/api";
import { getVietnameseFoodName } from "../utils/foodNames";
import { formatGoalNumber } from "./nutritionGoalUtils";

const METRICS = [
  ["total_users", "Tổng tài khoản", Users, "#15803d"],
  ["active_users", "Tài khoản được mở khóa", UserCheck, "#16a34a"],
  ["locked_users", "Tài khoản bị khóa", Lock, "#dc2626"],
  ["total_analyses", "Lượt phân tích", ScanLine, "#2563eb"],
  ["total_detected_foods", "Món được nhận diện", Utensils, "#d97706"],
  ["total_diary_entries", "Bữa ăn nhật ký", BookOpen, "#0891b2"],
  ["users_with_goals", "Đã thiết lập mục tiêu", Target, "#9333ea"],
  ["admin_users", "Quản trị viên", ShieldCheck, "#475569"],
];

export default function AdminOverview() {
  const [days, setDays] = useState(7);
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [refreshKey, setRefreshKey] = useState(0);

  useEffect(() => {
    let cancelled = false;

    async function load() {
      setLoading(true);
      setError("");
      setData(null);

      try {
        const result = await getAdminDashboard(days);
        if (!cancelled) setData(result);
      } catch (err) {
        if (!cancelled) {
          setError(err.message || "Không thể tải thống kê.");
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    load();

    return () => {
      cancelled = true;
    };
  }, [days, refreshKey]);

  const overview = data?.overview;

  const roleData = overview ? [
    { name: "Người dùng", value: overview.normal_users },
    { name: "Quản trị viên", value: overview.admin_users },
  ] : [];

  const foodData = (data?.top_foods ?? []).map((food) => ({
    ...food,
    name: getVietnameseFoodName(food.food_name),
  }));

  return (
    <div className="as-page">
      <div className="ng-toolbar">
        <div>
          <h2>Tổng quan hệ thống</h2>
          <p className="ng-muted">Các chỉ số tổng hợp từ cơ sở dữ liệu.</p>
        </div>

        <button
          className="ng-button ng-secondary"
          disabled={loading}
          onClick={() => setRefreshKey((value) => value + 1)}
        >
          <RefreshCw size={17} /> Làm mới
        </button>
      </div>

      {loading ? (
        <div className="ng-state" role="status">Đang tải thống kê...</div>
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
      ) : overview && (
        <>
          <div className="as-metrics">
            {METRICS.map(([key, label, Icon, color]) => (
              <div className="ng-card as-metric" key={key}>
                <span className="ng-icon" style={{ color, backgroundColor: `${color}14` }}>
                  <Icon size={24} />
                </span>
                <span className="ng-muted">{label}</span>
                <strong>{formatGoalNumber(overview[key])}</strong>
              </div>
            ))}
          </div>

          <div className="ng-card">
            <div className="ng-toolbar">
              <div>
                <h3>Hoạt động hệ thống</h3>
                <p className="ng-muted">
                  {data.period.start_date} - {data.period.end_date}
                </p>
              </div>

              <label>
                Khoảng thời gian
                <select
                  value={days}
                  onChange={(event) => setDays(Number(event.target.value))}
                >
                  <option value={7}>7 ngày gần nhất</option>
                  <option value={30}>30 ngày gần nhất</option>
                  <option value={90}>90 ngày gần nhất</option>
                </select>
              </label>
            </div>

            <div className="as-period-summary">
              <span>
                Lượt phân tích: <strong>{data.period_statistics.analyses}</strong>
              </span>
              <span>
                Bữa ăn nhật ký: <strong>{data.period_statistics.diary_entries}</strong>
              </span>
            </div>

            <div className="as-chart">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={data.daily_activity}>
                  <defs>
                    <linearGradient id="asAnalysisFill" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="#16a34a" stopOpacity={0.3} />
                      <stop offset="100%" stopColor="#16a34a" stopOpacity={0.02} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} />
                  <XAxis
                    dataKey="date"
                    tickFormatter={(value) =>
                      `${value.slice(8, 10)}/${value.slice(5, 7)}`
                    }
                    minTickGap={20}
                  />
                  <YAxis allowDecimals={false} width={35} />
                  <Tooltip />
                  <Legend />
                  <Area
                    type="monotone"
                    dataKey="analyses"
                    name="Lượt phân tích"
                    stroke="#16a34a"
                    strokeWidth={2}
                    fill="url(#asAnalysisFill)"
                  />
                  <Area
                    type="monotone"
                    dataKey="diary_entries"
                    name="Nhật ký"
                    stroke="#2563eb"
                    strokeWidth={2}
                    fill="#2563eb"
                    fillOpacity={0.08}
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="as-chart-grid">
            <div className="ng-card">
              <h3>Phân bố tài khoản</h3>

              {overview.total_users > 0 ? (
                <div className="as-chart">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={roleData}
                        dataKey="value"
                        nameKey="name"
                        innerRadius={60}
                        outerRadius={90}
                        paddingAngle={3}
                      >
                        <Cell fill="#16a34a" />
                        <Cell fill="#2563eb" />
                      </Pie>
                      <Tooltip />
                      <Legend />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              ) : (
                <p className="ng-muted">Chưa có tài khoản.</p>
              )}
            </div>

            <div className="ng-card">
              <h3>Tỷ lệ thiết lập mục tiêu</h3>

              <div className="as-goal-rate">
                {formatGoalNumber(overview.goal_configuration_rate)}%
              </div>

              <div className="ng-progress-track">
                <div style={{
                  width: `${Math.min(100, overview.goal_configuration_rate)}%`,
                  background: "#16a34a",
                }} />
              </div>

              <p>Đã thiết lập: <strong>{overview.users_with_goals}</strong></p>
              <p>Chưa thiết lập: <strong>{overview.users_without_goals}</strong></p>
            </div>
          </div>

          <div className="ng-card">
            <h3>Top 10 món ăn được nhận diện</h3>
            <p className="ng-muted">
              Thống kê theo số lần xuất hiện trong kết quả AI
              trong {days} ngày đã chọn.
            </p>

            {foodData.length ? (
              <div style={{
                width: "100%",
                height: Math.max(220, foodData.length * 44),
              }}>
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={foodData} layout="vertical">
                    <CartesianGrid strokeDasharray="3 3" horizontal={false} />
                    <XAxis type="number" allowDecimals={false} />
                    <YAxis type="category" dataKey="name" width={140} />
                    <Tooltip />
                    <Bar
                      dataKey="count"
                      name="Lượt nhận diện"
                      fill="#16a34a"
                      radius={[0, 6, 6, 0]}
                    />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            ) : (
              <div className="ng-state">Chưa có dữ liệu trong khoảng thời gian này.</div>
            )}
          </div>
        </>
      )}
    </div>
  );
}
