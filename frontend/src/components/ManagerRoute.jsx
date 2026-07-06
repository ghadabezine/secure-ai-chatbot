import { Navigate } from "react-router-dom";

export default function ManagerRoute({ children }) {
  const token = localStorage.getItem("token");
  const role = localStorage.getItem("role");

  if (!token) {
    return <Navigate to="/login" replace />;
  }
  if (role !== "manager" && role !== "admin") {
    return <Navigate to="/chat" replace />;
  }
  return children;
}