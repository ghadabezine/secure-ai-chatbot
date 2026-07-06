const STORAGE_KEYS = [
  "token",
  "role",
  "username",
  "clearance_level",
  "can_ask_sensitive",
];

export function saveUserSession(data) {
  localStorage.setItem("token", data.access_token);
  localStorage.setItem("role", data.role);
  localStorage.setItem("username", data.username);
  localStorage.setItem("clearance_level", data.clearance_level);
  localStorage.setItem(
    "can_ask_sensitive",
    data.can_ask_sensitive ? "true" : "false"
  );
}

export function saveUserProfile(profile) {
  localStorage.setItem("role", profile.role);
  localStorage.setItem("username", profile.username);
  localStorage.setItem("clearance_level", profile.clearance_level);
  localStorage.setItem(
    "can_ask_sensitive",
    profile.can_ask_sensitive ? "true" : "false"
  );
}

export function getUserSession() {
  return {
    token: localStorage.getItem("token"),
    role: localStorage.getItem("role"),
    username: localStorage.getItem("username"),
    clearance_level: localStorage.getItem("clearance_level"),
    can_ask_sensitive: localStorage.getItem("can_ask_sensitive") === "true",
  };
}

export function clearUserSession() {
  STORAGE_KEYS.forEach((key) => localStorage.removeItem(key));
}

export function isAdmin() {
  return localStorage.getItem("role") === "admin";
}

export function canViewDashboard() {
  const role = localStorage.getItem("role");
  return role === "manager" || role === "admin";
}

export function canManageDocuments() {
  const role = localStorage.getItem("role");
  return role === "manager" || role === "admin";
}
