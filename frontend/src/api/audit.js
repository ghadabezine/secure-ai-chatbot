import { apiFetch } from "./client.js";

export async function fetchAuditSummary() {
  return apiFetch("/audit/summary");
}
