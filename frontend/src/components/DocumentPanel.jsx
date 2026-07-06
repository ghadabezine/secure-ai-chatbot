import { useEffect, useRef, useState } from "react";
import {
  CLASSIFICATION_OPTIONS,
  deleteDocument,
  listDocuments,
  uploadDocument,
} from "../api/documents.js";
import { canManageDocuments } from "../utils/authStorage.js";

export default function DocumentPanel({ onStatusChange }) {
  const fileInputRef = useRef(null);
  const [documents, setDocuments] = useState([]);
  const [uploadClassification, setUploadClassification] = useState("internal");
  const [filterClassification, setFilterClassification] = useState("all");
  const [loadingList, setLoadingList] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [deletingFile, setDeletingFile] = useState("");
  const [panelError, setPanelError] = useState("");
  const [panelMessage, setPanelMessage] = useState("");

  const canManage = canManageDocuments();

  useEffect(() => {
    refreshDocuments();
  }, []);

  async function refreshDocuments() {
    setLoadingList(true);
    setPanelError("");

    try {
      const data = await listDocuments();
      setDocuments(data.documents || []);
    } catch (error) {
      setPanelError(error.message);
      setDocuments([]);
    } finally {
      setLoadingList(false);
    }
  }

  async function handleUpload(event) {
    const file = event.target.files?.[0];
    event.target.value = "";

    if (!file) {
      return;
    }

    setUploading(true);
    setPanelError("");
    setPanelMessage("");

    try {
      const data = await uploadDocument(file, uploadClassification);
      setPanelMessage(data.message || `Uploaded ${file.name}`);
      onStatusChange?.(`Uploaded ${file.name}`);
      await refreshDocuments();
    } catch (error) {
      setPanelError(error.message);
      onStatusChange?.(error.message);
    } finally {
      setUploading(false);
    }
  }

  async function handleDelete(filename) {
    const confirmed = window.confirm(`Remove "${filename}" from the index?`);
    if (!confirmed) {
      return;
    }

    setDeletingFile(filename);
    setPanelError("");
    setPanelMessage("");

    try {
      const data = await deleteDocument(filename);
      setPanelMessage(data.message || `Deleted ${filename}`);
      onStatusChange?.(`Deleted ${filename}`);
      await refreshDocuments();
    } catch (error) {
      setPanelError(error.message);
      onStatusChange?.(error.message);
    } finally {
      setDeletingFile("");
    }
  }

  const filteredDocuments =
    filterClassification === "all"
      ? documents
      : documents.filter((doc) => doc.classification === filterClassification);

  return (
    <aside className="documents-panel">
      <div className="documents-header">
        <h2>Documents</h2>
        <button
          type="button"
          className="secondary-button"
          onClick={refreshDocuments}
          disabled={loadingList || uploading}
        >
          {loadingList ? "Loading..." : "Refresh"}
        </button>
      </div>

      {canManage ? (
        <div className="upload-section">
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf,application/pdf"
            hidden
            onChange={handleUpload}
          />
          <button
            type="button"
            className="primary-button"
            onClick={() => fileInputRef.current?.click()}
            disabled={uploading}
          >
            {uploading ? "Uploading..." : "Upload PDF"}
          </button>
          <label className="classification-label" htmlFor="upload-classification">
            Upload classification
          </label>
          <select
            id="upload-classification"
            className="classification-select"
            value={uploadClassification}
            onChange={(event) => setUploadClassification(event.target.value)}
            disabled={uploading}
          >
            {CLASSIFICATION_OPTIONS.map((level) => (
              <option key={level} value={level}>
                {level}
              </option>
            ))}
          </select>
          <p className="panel-hint">
            PDF only, max 10 MB. Choose sensitivity before uploading.
          </p>
        </div>
      ) : (
        <p className="panel-hint">
          Document upload is restricted to Manager and Admin accounts.
        </p>
      )}

      {panelMessage && <div className="panel-message">{panelMessage}</div>}
      {panelError && <div className="panel-error">{panelError}</div>}

      <div className="documents-list">
        <div className="list-filter">
          <label className="classification-label" htmlFor="filter-classification">
            Filter by classification
          </label>
          <select
            id="filter-classification"
            className="classification-select"
            value={filterClassification}
            onChange={(event) => setFilterClassification(event.target.value)}
          >
            <option value="all">all ({documents.length})</option>
            {CLASSIFICATION_OPTIONS.map((level) => {
              const count = documents.filter((doc) => doc.classification === level).length;
              return (
                <option key={level} value={level}>
                  {level} ({count})
                </option>
              );
            })}
          </select>
        </div>

        {filteredDocuments.length === 0 && !loadingList && (
          <p className="empty-documents">
            {documents.length === 0
              ? "No indexed documents yet."
              : `No documents with classification "${filterClassification}".`}
          </p>
        )}

        {filteredDocuments.map((doc) => (
          <div key={doc.filename} className="document-item">
            <div className="document-info">
              <strong>{doc.filename}</strong>
              <span>{doc.chunk_count} chunks</span>
              <span className={`classification-tag tag-${doc.classification}`}>
                {doc.classification}
              </span>
            </div>
            {canManage && (
              <button
                type="button"
                className="danger-button"
                onClick={() => handleDelete(doc.filename)}
                disabled={deletingFile === doc.filename}
              >
                {deletingFile === doc.filename ? "..." : "Delete"}
              </button>
            )}
          </div>
        ))}
      </div>
    </aside>
  );
}