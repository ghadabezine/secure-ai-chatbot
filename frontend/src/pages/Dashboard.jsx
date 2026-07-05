import { useEffect, useState } from "react";
import Navbar from "../components/Navbar.jsx";
import { fetchAuditSummary } from "../api/audit.js";

export default function Dashboard() {
  const [summary, setSummary] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadSummary();
  }, []);

  async function loadSummary() {
    setLoading(true);
    setError("");
    try {
      const data = await fetchAuditSummary();
      setSummary(data);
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
        <h1>Security Dashboard</h1>

        {loading && <p>Loading audit summary...</p>}
        {error && <div className="error-banner">{error}</div>}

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
              <h2>Recent Events</h2>
              <table>
                <thead>
                  <tr>
                    <th>Timestamp</th>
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