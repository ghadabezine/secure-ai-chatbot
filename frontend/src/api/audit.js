const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

function authHeaders() {
  const token = localStorage.getItem("token");
  return { Authorization: `Bearer ${token}` };
}

export async function fetchAuditSummary() {
  const response = await fetch(`${API_BASE_URL}/audit/summary`, {
    headers: authHeaders(),
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    if (response.status === 401) {
      throw new Error("401: Session expirée, veuillez vous reconnecter.");
    }
    if (response.status === 403) {
      throw new Error("Accès réservé aux managers.");
    }
    throw new Error(data.detail || "Failed to load audit summary.");
  }

  return data;
}
