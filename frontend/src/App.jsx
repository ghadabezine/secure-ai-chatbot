import { useEffect, useRef, useState } from "react";
import { sendChatMessage } from "./api/chat.js";
import DocumentPanel from "./components/DocumentPanel.jsx";

function formatSource(source) {
  const page =
    source.page_number != null ? ` · page ${source.page_number}` : "";
  return `${source.source} · chunk ${source.chunk_number}${page}`;
}

function RiskBadge({ riskLevel, blocked }) {
  if (!riskLevel) {
    return null;
  }

  const label = blocked ? "High risk · Blocked" : `${riskLevel} risk`;
  return (
    <span className={`risk-badge risk-${riskLevel}${blocked ? " blocked" : ""}`}>
      {label}
    </span>
  );
}

export default function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [statusMessage, setStatusMessage] = useState("");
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
      <header className="header">
        <h1>Secure AI Chatbot</h1>
        <p>Upload documents, ask questions, and review security feedback</p>
      </header>

      {statusMessage && (
        <div className="status-banner">{statusMessage}</div>
      )}

      <div className="app-layout">
        <DocumentPanel onStatusChange={setStatusMessage} />

        <main className="chat-panel">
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
                {message.securityReasons?.length > 0 && (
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
