import { useEffect, useRef, useState } from "react";
import { sendChatMessage } from "./api/chat.js";

function formatSource(source) {
  return `${source.source} (chunk ${source.chunk_number})`;
}

export default function App() {
  const [messages, setMessages] = useState([]);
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
        <p>Ask questions about company documents</p>
      </header>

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
              className={`message message-${message.role}`}
            >
              <div className="message-label">
                {message.role === "user" ? "You" : "Assistant"}
              </div>
              <div className="message-content">{message.content}</div>
              {message.sources?.length > 0 && (
                <div className="message-sources">
                  <span>Sources:</span>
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
  );
}
