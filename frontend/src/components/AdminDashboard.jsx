import { useState } from "react";
import {
  LayoutDashboard, Users, Target, ShieldCheck,
} from "lucide-react";
import { motion } from "motion/react";
import AdminUsers from "./AdminUsers";
import AdminOverview from "./AdminOverview";
import AdminGoals from "./AdminGoals";
import "./NutritionGoals.css";
import "./AdminStatistics.css";
import "./AdminModern.css";

const TABS = [
  { id: "overview", label: "Tổng quan", Icon: LayoutDashboard },
  { id: "users", label: "Quản lý tài khoản", Icon: Users },
  { id: "goals", label: "Quản lý mục tiêu", Icon: Target },
];

export default function AdminDashboard() {
  const [activeTab, setActiveTab] = useState("overview");

  return (
    <section className="as-shell">
      <div className="ng-hero am-hero">
        <div>
          <span className="ng-eyebrow">TRUNG TÂM QUẢN TRỊ</span>
          <h1>Quản trị hệ thống</h1>
          <p>Quản lý người dùng và theo dõi hoạt động FoodCalorieAI.</p>
        </div>
        <ShieldCheck size={64} strokeWidth={1.4} />
      </div>

      <nav className="as-tabs" aria-label="Điều hướng quản trị">
        {TABS.map(({ id, label, Icon }) => (
          <button
            key={id}
            type="button"
            aria-pressed={activeTab === id}
            className={`as-tab ${activeTab === id ? "active" : ""}`}
            onClick={() => setActiveTab(id)}
          >
            <Icon size={20} />
            {label}
          </button>
        ))}
      </nav>

      <motion.div
        key={activeTab}
        initial={{ opacity: 0, y: 8 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.2 }}
      >
        {activeTab === "overview" && <AdminOverview />}
        {activeTab === "users" && <AdminUsers />}
        {activeTab === "goals" && <AdminGoals />}
      </motion.div>
    </section>
  );
}
