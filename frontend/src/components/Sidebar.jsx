import {
  House,
  ScanLine,
  History,
  BookOpen,
  Target,
  UserRound,
  ShieldCheck
} from "lucide-react";



const menuItems = [
  { id: "home", icon: <House size={21} />, label: "Trang chủ" },
  { id: "analyze", icon: <ScanLine size={21} />, label: "Phân tích món ăn" },
  { id: "history", icon: <History size={21} />, label: "Lịch sử phân tích" },
  { id: "diary", icon: <BookOpen size={21} />, label: "Nhật ký dinh dưỡng" },
  { id: "goals", icon: <Target size={21} />, label: "Mục tiêu dinh dưỡng" },
  { id: "profile", icon: <UserRound size={21} />, label: "Hồ sơ cá nhân" },
];


function Sidebar({
  isOpen,
  activePage,
  onNavigate,
  onLogout,
  isAdmin,
}) {
  const items = isAdmin
    ? [
        ...menuItems,
        {
          id: "admin",
          icon: <ShieldCheck size={21} />,
          label: "Quản trị hệ thống",
        },
      ]
    : menuItems;

  return (
    <>
      {isOpen && (
        <button
          type="button"
          className="sidebar-overlay"
          aria-label="Đóng menu"
          onClick={() => onNavigate(null)}
        />
      )}

      <aside
        className={`app-sidebar ${isOpen ? "open" : ""}`}
        aria-label="Menu điều hướng"
      >
        <div className="sidebar-heading">
          <span className="sidebar-title">MENU</span>
        </div>

        <nav className="sidebar-nav">
          {items.map((item) => (
            <button
              key={item.id}
              type="button"
              className={`sidebar-link ${
                activePage === item.id ? "active" : ""
              }`}
              onClick={() => onNavigate(item.id)}
            >
              <span className="sidebar-icon">
                {item.icon}
              </span>
              <span>{item.label}</span>
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <button
            type="button"
            className="sidebar-logout"
            onClick={onLogout}
          >
            <span>⇥</span>
            <span>Đăng xuất</span>
          </button>
        </div>
      </aside>
    </>
  );
}

export default Sidebar;
