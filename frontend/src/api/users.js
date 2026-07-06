import { apiFetch } from "./client.js";

export async function fetchUsers() {
  return apiFetch("/users");
}

export async function createUser(payload) {
  return apiFetch("/users", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function updateUser(username, payload) {
  return apiFetch(`/users/${encodeURIComponent(username)}`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}

export const ROLE_OPTIONS = ["employee", "manager", "admin"];

export const CLEARANCE_OPTIONS = [
  "public",
  "internal",
  "confidential",
  "restricted",
];
