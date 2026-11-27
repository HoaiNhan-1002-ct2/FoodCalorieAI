
export function formatNumber(value, digits = 2) {
  if (value == null) return "—";

  const number = Number(value);

  if (!Number.isFinite(number)) return "—";

  return number.toLocaleString("vi-VN", {
    maximumFractionDigits: digits,
  });
}
