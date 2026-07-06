import { apiFetch } from "./client.js";

export async function sendChatMessage(message) {
  return apiFetch("/chat", {
    method: "POST",
    body: JSON.stringify({ message }),
  });
}
