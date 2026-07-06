import { apiFetch } from "./client.js";

export async function uploadDocument(file, classification = "internal") {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("classification", classification);

  return apiFetch("/documents/upload", {
    method: "POST",
    body: formData,
  });
}

export async function listDocuments() {
  return apiFetch("/documents");
}

export async function deleteDocument(filename) {
  return apiFetch(`/documents/${encodeURIComponent(filename)}`, {
    method: "DELETE",
  });
}

export const CLASSIFICATION_OPTIONS = [
  "public",
  "internal",
  "confidential",
  "restricted",
];
