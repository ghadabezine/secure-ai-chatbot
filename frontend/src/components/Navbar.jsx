import { useNavigate, useLocation } from "react-router-dom";
import {
  canViewDashboard,
  clearUserSession,
  getUserSession,
  isAdmin,
} from "../utils/authStorage.js";

export default function Navbar() {
  const navigate = useNavigate();
  const location = useLocation();
  const { role, username, clearance_level } = getUserSession();

  function handleLogout() {
    clearUserSession();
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
        <button
          className={isActive("/documents")}
          onClick={() => navigate("/documents")}
        >
          Documents
        </button>
        {canViewDashboard() && (
          <button
            className={isActive("/dashboard")}
            onClick={() => navigate("/dashboard")}
          >
            Security Dashboard
          </button>
        )}
        {canViewDashboard() && (
          <button
            className={isActive("/evaluation")}
            onClick={() => navigate("/evaluation")}
          >
            Evaluation
          </button>
        )}
        {canViewDashboard() && (
          <button
            className={isActive("/simulator")}
            onClick={() => navigate("/simulator")}
          >
            Attack Simulator
          </button>
        )}
        {isAdmin() && (
          <button className={isActive("/users")} onClick={() => navigate("/users")}>
            Users
          </button>
        )}
        <button
          className={isActive("/profile")}
          onClick={() => navigate("/profile")}
        >
          Profile
        </button>
      </div>
      <div className="navbar-user">
        <span className={`role-badge role-${role}`}>
          {username} · {role} · {clearance_level}
        </span>
        <button type="button" className="logout-button" onClick={handleLogout}>
          Logout
        </button>
      </div>
    </nav>
  );
}
