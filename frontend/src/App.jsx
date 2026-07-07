import { useEffect, useRef, useState } from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { sendChatMessage } from "./api/chat.js";
import { submitFeedback } from "./api/feedback.js";
import Navbar from "./components/Navbar.jsx";
import Login from "./pages/Login.jsx";
import Documents from "./pages/Documents.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import ProtectedRoute from "./components/ProtectedRoute.jsx";
import ManagerRoute from "./components/ManagerRoute.jsx";
import AdminRoute from "./components/AdminRoute.jsx";
import Users from "./pages/Users.jsx";
import Profile from "./pages/Profile.jsx";
import Evaluation from "./pages/Evaluation.jsx";
import SecuritySimulator from "./pages/SecuritySimulator.jsx";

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

function ConfidenceBadge({ score, level, reasons }) {
  if (score == null && !level) {
    return null;
  }

  const label = score != null ? `Confidence ${score}%` : `Confidence ${level}`;
  return (
    <span
      className={`confidence-badge confidence-${level || "low"}`}
      title={reasons?.join(" · ")}
    >
      {label}
    </span>
  );
}

function MessageFeedback({ message, messageIndex, onRate, feedbackError }) {
  if (message.role !== "assistant" || !message.messageId) {
    return null;
  }

  return (
    <div className="message-feedback">
      <span className="feedback-label">Was this helpful?</span>
      <button
        type="button"
        className={`feedback-button${message.feedback === 1 ? " active" : ""}`}
        onClick={() => onRate(messageIndex, 1)}
        aria-label="Thumbs up"
      >
        👍
      </button>
      <button
        type="button"
        className={`feedback-button${message.feedback === -1 ? " active" : ""}`}
        onClick={() => onRate(messageIndex, -1)}
        aria-label="Thumbs down"
      >
        👎
      </button>
      {message.feedback != null && (
        <span className="feedback-thanks">Thanks for your feedback</span>
      )}
      {feedbackError && <span className="feedback-error">{feedbackError}</span>}
    </div>
  );
}

function WhyAnswerPanel({ explanation, expanded, onToggle }) {
  if (!explanation) {
    return null;
  }

  return (
    <div className="why-answer-panel">
      <button type="button" className="explain-toggle" onClick={onToggle}>
        {expanded ? "Hide why this answer?" : "Why this answer?"}
      </button>
      {expanded && (
        <div className="explain-panel">
          <p className="explain-summary">{explanation.decision_summary}</p>
          <div className="explain-grid">
            <div className="explain-block">
              <h4>Security</h4>
              <ul>
                <li>
                  <strong>Decision:</strong> {explanation.decision}
                </li>
                <li>
                  <strong>Risk:</strong> {explanation.security?.risk_level}
                </li>
                <li>
                  <strong>Reason:</strong> {explanation.security?.reason}
                </li>
              </ul>
            </div>
            {explanation.retrieval && (
              <div className="explain-block">
                <h4>Retrieval</h4>
                <p>{explanation.retrieval.summary}</p>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

function ChatApp({ messages, setMessages }) {
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [feedbackError, setFeedbackError] = useState("");
  const [expandedExplainIndex, setExpandedExplainIndex] = useState(null);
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
          messageId: data.message_id,
          questionPreview: trimmed,
          sources: data.sources || [],
          timestamp: data.timestamp,
          riskLevel: data.risk_level,
          blocked: data.blocked ?? false,
          securityReasons: data.security_reasons || [],
          confidenceScore: data.confidence_score,
          confidenceLevel: data.confidence_level,
          confidenceReasons: data.confidence_reasons || [],
          explanation: data.explanation || null,
          feedback: null,
        },
      ]);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleFeedback(messageIndex, rating) {
    const message = messages[messageIndex];
    if (!message?.messageId) {
      return;
    }

    setFeedbackError("");
    try {
      await submitFeedback({
        message_id: message.messageId,
        rating,
        question_preview: message.questionPreview,
        answer_preview: message.content,
      });
      setMessages((prev) =>
        prev.map((item, index) =>
          index === messageIndex ? { ...item, feedback: rating } : item
        )
      );
    } catch (err) {
      setFeedbackError(err.message);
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
                    <>
                      <RiskBadge
                        riskLevel={message.riskLevel}
                        blocked={message.blocked}
                      />
                      <ConfidenceBadge
                        score={message.confidenceScore}
                        level={message.confidenceLevel}
                        reasons={message.confidenceReasons}
                      />
                    </>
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
                {message.role === "assistant" && message.explanation && (
                  <WhyAnswerPanel
                    explanation={message.explanation}
                    expanded={expandedExplainIndex === index}
                    onToggle={() =>
                      setExpandedExplainIndex(
                        expandedExplainIndex === index ? null : index
                      )
                    }
                  />
                )}
                <MessageFeedback
                  message={message}
                  messageIndex={index}
                  onRate={handleFeedback}
                  feedbackError={feedbackError}
                />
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
        <Route
          path="/users"
          element={
            <AdminRoute>
              <Users />
            </AdminRoute>
          }
        />
        <Route
          path="/evaluation"
          element={
            <ManagerRoute>
              <Evaluation />
            </ManagerRoute>
          }
        />
        <Route
          path="/simulator"
          element={
            <ManagerRoute>
              <SecuritySimulator />
            </ManagerRoute>
          }
        />
        <Route
          path="/profile"
          element={
            <ProtectedRoute>
              <Profile />
            </ProtectedRoute>
          }
        />
        <Route path="*" element={<Navigate to="/chat" replace />} />
      </Routes>
    </BrowserRouter>
  );
}