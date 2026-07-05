import { useState } from "react";
import Navbar from "../components/Navbar.jsx";
import DocumentPanel from "../components/DocumentPanel.jsx";

export default function Documents() {
  const [statusMessage, setStatusMessage] = useState("");

  return (
    <div className="app">
      <Navbar />
      {statusMessage && <div className="status-banner">{statusMessage}</div>}
      <div className="app-layout documents-page">
        <DocumentPanel onStatusChange={setStatusMessage} />
      </div>
    </div>
  );
}