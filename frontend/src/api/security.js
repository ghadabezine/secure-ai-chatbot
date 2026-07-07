import { apiFetch } from "./client.js";

const SIMULATION_TIMEOUT_MS = 600_000;

export async function fetchAttackSuite() {
  return apiFetch("/security/attacks");
}

export async function runAttackSimulation() {
  return apiFetch("/security/simulate", {
    method: "POST",
    timeoutMs: SIMULATION_TIMEOUT_MS,
  });
}

export async function fetchLatestSimulation() {
  return apiFetch("/security/simulations/latest");
}

export async function fetchSimulationHistory(limit = 10) {
  return apiFetch(`/security/simulations/history?limit=${limit}`);
}

export async function fetchSimulationRun(runId) {
  return apiFetch(`/security/simulations/${runId}`);
}
