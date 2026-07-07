import { apiFetch } from "./client.js";

const TEST_CASES_TIMEOUT_MS = 60_000;
const EVALUATION_RUN_TIMEOUT_MS = 600_000;

export async function fetchTestCases() {
  return apiFetch("/evaluation/test-cases", { timeoutMs: TEST_CASES_TIMEOUT_MS });
}

export async function runEvaluation() {
  return apiFetch("/evaluation/run", {
    method: "POST",
    timeoutMs: EVALUATION_RUN_TIMEOUT_MS,
  });
}

export async function fetchLatestEvaluation() {
  return apiFetch("/evaluation/runs/latest");
}
