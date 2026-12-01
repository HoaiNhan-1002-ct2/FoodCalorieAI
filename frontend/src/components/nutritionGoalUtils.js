import { Flame, Beef, Wheat, Droplets } from "lucide-react";

export const NUTRIENTS = [
  { key: "calories", label: "Năng lượng", unit: "kcal", max: 10000, color: "#16a34a", Icon: Flame },
  { key: "protein", label: "Protein", unit: "g", max: 1000, color: "#2563eb", Icon: Beef },
  { key: "carbs", label: "Carbohydrate", unit: "g", max: 2000, color: "#d97706", Icon: Wheat },
  { key: "fat", label: "Chất béo", unit: "g", max: 1000, color: "#9333ea", Icon: Droplets },
];

export function vietnamToday() {
  return new Intl.DateTimeFormat("en-CA", {
    timeZone: "Asia/Ho_Chi_Minh",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).format(new Date());
}

export function formatGoalNumber(value) {
  return Number(value ?? 0).toLocaleString("vi-VN", {
    maximumFractionDigits: 2,
  });
}
