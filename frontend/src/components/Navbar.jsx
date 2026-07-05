import { useNavigate, useLocation } from "react-router-dom";

export default function Navbar() {
  const navigate = useNavigate();
  const location = useLocation();
  const role = localStorage.getItem("role");
  const username = localStorage.getItem("username");

  function handleLogout() {
    localStorage.removeItem("token");
    localStorage.removeItem("role");
    localStorage.removeItem("username");
    navigate("/login");
  }

  function isActive(path) {
    return location.pathname === path ? "nav-link active" : "nav-link";
  }

  return (
    <nav className="navbar">
      <div className="navbar-brand">
        <span className="status-dot" aria-hidden="true"></span>
        Secure AI Chatbot
      </div>
      <div className="navbar-links">
        <button className={isActive("/chat")} onClick={() => navigate("/chat")}>
          Chat
        </button>
        <button className={isActive("/documents")} onClick={() => navigate("/documents")}>
          Documents
        </button>
        {role === "manager" && (
          <button className={isActive("/dashboard")} onClick={() => navigate("/dashboard")}>
            Security Dashboard
          </button>
        )}
      </div>
      <div className="navbar-user">
        <span className={`role-badge role-${role}`}>
          {username} · {role}
        </span>
        <button type="button" className="logout-button" onClick={handleLogout}>
          Logout
        </button>
      </div>
    </nav>
  );
}