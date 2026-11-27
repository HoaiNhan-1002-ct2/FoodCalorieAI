
function Header({ onMenuClick, showMenu = false }) {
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
            >
              ☰
            </button>
          )}

          <div className="logo">
            <span className="logo-icon">✦</span>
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
