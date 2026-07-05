const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

function authHeaders() {
  const token = localStorage.getItem("token");
  return { Authorization: `Bearer ${token}` };
}

async function parseResponse(response) {
  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    if (response.status === 401) {
      throw new Error("401: Session expirée, veuillez vous reconnecter.");
    }
    const detail = data.detail;
    const message = Array.isArray(detail)
      ? detail.map((item) => item.msg).join(", ")
      : detail || "Request failed.";
    throw new Error(message);
  }

  return data;
}

export async function uploadDocument(file, classification = "internal") {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("classification", classification);

  const response = await fetch(`${API_BASE_URL}/documents/upload`, {
    method: "POST",
    headers: authHeaders(),
    body: formData,
  });

  return parseResponse(response);
}

export async function listDocuments() {
  const response = await fetch(`${API_BASE_URL}/documents`, {
    headers: authHeaders(),
  });
  return parseResponse(response);
}

export async function deleteDocument(filename) {
  const response = await fetch(
    `${API_BASE_URL}/documents/${encodeURIComponent(filename)}`,
    {
      method: "DELETE",
      headers: authHeaders(),
    }
  );

  return parseResponse(response);
}

export const CLASSIFICATION_OPTIONS = [
  "public",
  "internal",
  "confidential",
  "restricted",
];