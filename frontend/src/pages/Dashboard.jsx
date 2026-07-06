import { useEffect, useState } from "react";
import Navbar from "../components/Navbar.jsx";
import { fetchAuditSummary } from "../api/audit.js";
import { fetchFeedbackStats } from "../api/feedback.js";

export default function Dashboard() {
  const [summary, setSummary] = useState(null);
  const [feedbackStats, setFeedbackStats] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboard();
  }, []);

  async function loadDashboard() {
    setLoading(true);
    setError("");
    try {
      const [auditData, feedbackData] = await Promise.all([
        fetchAuditSummary(),
        fetchFeedbackStats(),
      ]);
      setSummary(auditData);
      setFeedbackStats(feedbackData);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="dashboard">
      <Navbar />

      <div className="dashboard-content">
        <div className="page-header">
          <div>
            <h1>Security Dashboard</h1>
            <p className="page-subtitle">
              Audit events from PostgreSQL and user feedback analytics.
            </p>
          </div>
          <button type="button" className="secondary-button" onClick={loadDashboard}>
            Refresh
          </button>
        </div>

        {loading && <p>Loading dashboard...</p>}
        {error && <div className="error-banner">{error}</div>}

        {feedbackStats && (
          <>
            <div className="dashboard-stats">
              <div className="stat-card">
                <span className="stat-label">Total Feedback</span>
                <span className="stat-value">{feedbackStats.total_feedback}</span>
              </div>
              <div className="stat-card">
                <span className="stat-label">Thumbs Up</span>
                <span className="stat-value stat-positive">{feedbackStats.thumbs_up}</span>
              </div>
              <div className="stat-card">
                <span className="stat-label">Thumbs Down</span>
                <span className="stat-value stat-negative">{feedbackStats.thumbs_down}</span>
              </div>
              <div className="stat-card">
                <span className="stat-label">Satisfaction</span>
                <span className="stat-value">
                  {(feedbackStats.satisfaction_rate * 100).toFixed(0)}%
                </span>
              </div>
            </div>

            <div className="dashboard-breakdown">
              <h2>Feedback Summary</h2>
              <p className="panel-hint">
                Average rating score: {feedbackStats.average_rating} (range -1 to +1).
                Users can change their vote; each answer counts once per user.
              </p>
            </div>

            {feedbackStats.recent_negative.length > 0 && (
              <div className="dashboard-events">
                <h2>Recent Negative Feedback</h2>
                <table>
                  <thead>
                    <tr>
                      <th>Timestamp</th>
                      <th>User</th>
                      <th>Question</th>
                      <th>Answer</th>
                    </tr>
                  </thead>
                  <tbody>
                    {feedbackStats.recent_negative.map((item) => (
                      <tr key={item.id}>
                        <td>{item.timestamp}</td>
                        <td>{item.username}</td>
                        <td>{item.question_preview || "—"}</td>
                        <td>{item.answer_preview || "—"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </>
        )}

        {summary && (
          <>
            <div className="dashboard-stats">
              <div className="stat-card">
                <span className="stat-label">Total Questions</span>
                <span className="stat-value">{summary.total_questions}</span>
              </div>
              <div className="stat-card">
                <span className="stat-label">Blocked Requests</span>
                <span className="stat-value">{summary.blocked_requests}</span>
              </div>
            </div>

            <div className="dashboard-breakdown">
              <h2>Risk Breakdown</h2>
              <ul>
                {Object.entries(summary.risk_breakdown).map(([level, count]) => (
                  <li key={level}>
                    {level}: {count}
                  </li>
                ))}
              </ul>
            </div>

            <div className="dashboard-breakdown">
              <h2>Category Breakdown</h2>
              <ul>
                {Object.entries(summary.category_breakdown).map(([category, count]) => (
                  <li key={category}>
                    {category}: {count}
                  </li>
                ))}
              </ul>
            </div>

            <div className="dashboard-events">
              <h2>Recent Audit Events</h2>
              <table>
                <thead>
                  <tr>
                    <th>Timestamp</th>
                    <th>User</th>
                    <th>Type</th>
                    <th>Message</th>
                    <th>Risk</th>
                    <th>Blocked</th>
                  </tr>
                </thead>
                <tbody>
                  {summary.recent_events.map((event, index) => (
                    <tr key={index}>
                      <td>{event.timestamp}</td>
                      <td>{event.username || "—"}</td>
                      <td>{event.event_type}</td>
                      <td>{event.message_preview}</td>
                      <td>{event.risk_level}</td>
                      <td>{event.blocked ? "Yes" : "No"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
