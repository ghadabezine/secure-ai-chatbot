import { apiFetch } from "./client.js";

export async function submitFeedback(payload) {
  return apiFetch("/feedback", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function fetchFeedbackStats() {
  return apiFetch("/feedback/stats");
}
