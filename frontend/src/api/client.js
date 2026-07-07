const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

const DEFAULT_REQUEST_TIMEOUT_MS = 15000;

export function getToken() {
  return localStorage.getItem("token");
}

export async function apiFetch(path, options = {}) {
  const token = getToken();
  const headers = {
    ...(options.body instanceof FormData ? {} : { "Content-Type": "application/json" }),
    ...(options.headers || {}),
  };

  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const timeoutMs = options.timeoutMs ?? DEFAULT_REQUEST_TIMEOUT_MS;
  const { timeoutMs: _ignored, ...fetchOptions } = options;

  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), timeoutMs);

  try {
    const response = await fetch(`${API_BASE_URL}${path}`, {
      ...fetchOptions,
      headers,
      signal: controller.signal,
    });

    if (response.status === 204) {
      return null;
    }

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
      const detail = data.detail;
      const message = Array.isArray(detail)
        ? detail.map((item) => item.msg || item).join(", ")
        : detail || `Request failed (${response.status})`;

      if (response.status === 401) {
        throw new Error("Session expired. Please log in again.");
      }

      throw new Error(message);
    }

    return data;
  } catch (error) {
    if (error.name === "AbortError") {
      const isLongRunning = timeoutMs > DEFAULT_REQUEST_TIMEOUT_MS;
      throw new Error(
        isLongRunning
          ? "Request timed out. RAG evaluation can take several minutes — try again or run: python backend/scripts/run_rag_evaluation.py"
          : "Request timed out. Is the backend running at " + API_BASE_URL + "?"
      );
    }
    if (error instanceof TypeError) {
      throw new Error(
        "Cannot reach the backend at " + API_BASE_URL + ". Start it with: cd backend && python -m uvicorn main:app --reload"
      );
    }
    throw error;
  } finally {
    clearTimeout(timeoutId);
  }
}
