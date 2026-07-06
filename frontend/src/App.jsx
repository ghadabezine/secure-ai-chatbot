import { useEffect, useRef, useState } from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { sendChatMessage } from "./api/chat.js";
import Navbar from "./components/Navbar.jsx";
import Login from "./pages/Login.jsx";
import Documents from "./pages/Documents.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import ProtectedRoute from "./components/ProtectedRoute.jsx";
import ManagerRoute from "./components/ManagerRoute.jsx";

function formatSource(source) {
  const page =
    source.page_number != null ? ` · page ${source.page_number}` : "";
  const classification = source.classification
    ? ` · ${source.classification}`
    : "";
  const distance =
    source.distance != null ? ` · distance ${source.distance.toFixed(3)}` : "";
  return `${source.source} · chunk ${source.chunk_number}${page}${classification}${distance}`;
}

function RiskBadge({ riskLevel, blocked }) {
  if (!riskLevel) {
    return null;
  }

  const labels = {
    low: "Low risk",
    medium: "Medium risk",
    high: "High risk",
  };
  const label = blocked ? "High risk · Blocked" : labels[riskLevel] || `${riskLevel} risk`;
  return (
    <span className={`risk-badge risk-${riskLevel}${blocked ? " blocked" : ""}`}>
      {label}
    </span>
  );
}

function ChatApp({ messages, setMessages }) {
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  async function handleSubmit(event) {
    event.preventDefault();

    const trimmed = input.trim();
    if (!trimmed || loading) {
      return;
    }

    setError("");
    setInput("");
    setMessages((prev) => [...prev, { role: "user", content: trimmed }]);
    setLoading(true);

    try {
      const data = await sendChatMessage(trimmed);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: data.answer,
          sources: data.sources || [],
          timestamp: data.timestamp,
          riskLevel: data.risk_level,
          blocked: data.blocked ?? false,
          securityReasons: data.security_reasons || [],
        },
      ]);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app">
      <Navbar />

      <div className="app-layout">
        <main className="chat-panel chat-panel-full">
          <div className="messages">
            {messages.length === 0 && !loading && (
              <div className="empty-state">
                Send a message to start the conversation.
              </div>
            )}

            {messages.map((message, index) => (
              <div
                key={`${message.role}-${index}`}
                className={`message message-${message.role}${
                  message.blocked ? " message-blocked" : ""
                }`}
              >
                <div className="message-header">
                  <span className="message-label">
                    {message.role === "user" ? "You" : "Assistant"}
                  </span>
                  {message.role === "assistant" && (
                    <RiskBadge
                      riskLevel={message.riskLevel}
                      blocked={message.blocked}
                    />
                  )}
                </div>
                <div className="message-content">{message.content}</div>
                {message.blocked && message.securityReasons?.length > 0 && (
                  <div className="message-blocked-reasons">
                    <strong>Blocked:</strong> {message.securityReasons.join(" ")}
                  </div>
                )}
                {!message.blocked && message.securityReasons?.length > 0 && (
                  <div className="message-security-reasons">
                    <strong>Security note:</strong>{" "}
                    {message.securityReasons.join(" ")}
                  </div>
                )}
                {message.sources?.length > 0 && (
                  <div className="message-sources">
                    <span>Sources</span>
                    <ul>
                      {message.sources.map((source, sourceIndex) => (
                        <li key={`${source.source}-${sourceIndex}`}>
                          {formatSource(source)}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            ))}

            {loading && (
              <div className="message message-assistant">
                <div className="message-label">Assistant</div>
                <div className="message-content loading">Thinking...</div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {error && <div className="error-banner">{error}</div>}

          <form className="input-form" onSubmit={handleSubmit}>
            <input
              type="text"
              value={input}
              onChange={(event) => setInput(event.target.value)}
              placeholder="Type your question..."
              disabled={loading}
              aria-label="Chat message"
            />
            <button type="submit" disabled={loading || !input.trim()}>
              Send
            </button>
          </form>
        </main>
      </div>
    </div>
  );
}

export default function App() {
  const [messages, setMessages] = useState([]);

  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route
          path="/chat"
          element={
            <ProtectedRoute>
              <ChatApp messages={messages} setMessages={setMessages} />
            </ProtectedRoute>
          }
        />
        <Route
          path="/documents"
          element={
            <ProtectedRoute>
              <Documents />
            </ProtectedRoute>
          }
        />
        <Route
          path="/dashboard"
          element={
            <ManagerRoute>
              <Dashboard />
            </ManagerRoute>
          }
        />
        <Route path="*" element={<Navigate to="/chat" replace />} />
      </Routes>
    </BrowserRouter>
  );
}