import { Menu, ScanLine, ArrowLeft } from "lucide-react";

function Header({
  onMenuClick,
  showMenu = false,
  showBack = false,
  onBackClick,
}) {
  return (
    <header className="header">
      <div className="container header-inner">
        <div className="header-brand">

          {showMenu && (
            <button
              type="button"
              className="menu-toggle"
              onClick={onMenuClick}
              aria-label="Mở hoặc đóng menu"
              title="Menu"
            >
              <Menu size={23} />
            </button>
          )}

          {showBack && (
            <button
              type="button"
              className="header-back-button"
              onClick={onBackClick}
              aria-label="Quay lại trang trước"
              title="Quay lại trang trước"
            >
              <ArrowLeft size={23} strokeWidth={2.2} />
            </button>
          )}

          <div className="logo">
            <span className="logo-icon">
              <ScanLine size={25} />
            </span>
            FoodCalorie<span>AI</span>
          </div>

        </div>

        <span className="header-tag">
          AI Nutrition Assistant
        </span>
      </div>
    </header>
  );
}

export default Header;