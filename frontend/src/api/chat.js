const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export async function sendChatMessage(message) {
  const token = localStorage.getItem("token");

  const response = await fetch(`${API_BASE_URL}/chat`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify({ message }),
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    if (response.status === 401) {
      throw new Error("401: Session expirée, veuillez vous reconnecter.");
    }
    throw new Error(data.detail || "Failed to get a response from the server.");
  }

  return data;
}