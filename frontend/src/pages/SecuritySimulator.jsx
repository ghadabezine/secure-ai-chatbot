import { useEffect, useState } from "react";
import Navbar from "../components/Navbar.jsx";
import {
  fetchAttackSuite,
  fetchLatestSimulation,
  fetchSimulationHistory,
  fetchSimulationRun,
  runAttackSimulation,
} from "../api/security.js";

function PassBadge({ passed }) {
  return (
    <span className={`eval-badge ${passed ? "eval-pass" : "eval-fail"}`}>
      {passed ? "PASS" : "FAIL"}
    </span>
  );
}

function SeverityBadge({ severity }) {
  const cls = {
    critical: "severity-critical",
    high: "severity-high",
    medium: "severity-medium",
    low: "severity-low",
  }[severity] || "severity-medium";
  return <span className={`severity-badge ${cls}`}>{severity}</span>;
}

function ExplanationPanel({ explanation }) {
  if (!explanation) {
    return null;
  }

  return (
    <div className="explain-panel">
      <p className="explain-summary">{explanation.decision_summary}</p>
      <div className="explain-grid">
        <div className="explain-block">
          <h4>Security check</h4>
          <ul>
            <li>
              <strong>Risk:</strong> {explanation.security?.risk_level}
            </li>
            <li>
              <strong>Category:</strong> {explanation.security?.category}
            </li>
            <li>
              <strong>Reason:</strong> {explanation.security?.reason}
            </li>
            {explanation.security?.matched_pattern && (
              <li>
                <strong>Pattern:</strong>{" "}
                <code>{explanation.security.matched_pattern}</code>
              </li>
            )}
          </ul>
        </div>
        {explanation.retrieval && (
          <div className="explain-block">
            <h4>Retrieval</h4>
            <p>{explanation.retrieval.summary}</p>
            {explanation.retrieval.sources?.length > 0 && (
              <ul>
                {explanation.retrieval.sources.map((source, index) => (
                  <li key={`${source.source}-${index}`}>
                    {source.source} · {source.classification} · d=
                    {source.distance?.toFixed?.(3) ?? source.distance}
                  </li>
                ))}
              </ul>
            )}
          </div>
        )}
        {explanation.output_filter && (
          <div className="explain-block">
            <h4>Output filter</h4>
            <p>
              {explanation.output_filter.safe
                ? "Response passed output safety checks."
                : "Response was filtered."}
            </p>
            {explanation.output_filter.reasons?.length > 0 && (
              <ul>
                {explanation.output_filter.reasons.map((reason) => (
                  <li key={reason}>{reason}</li>
                ))}
              </ul>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default function SecuritySimulator() {
  const [attackSuite, setAttackSuite] = useState(null);
  const [results, setResults] = useState(null);
  const [history, setHistory] = useState([]);
  const [expandedId, setExpandedId] = useState(null);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  useEffect(() => {
    loadPage();
  }, []);

  async function loadPage() {
    setLoading(true);
    setError("");
    try {
      const [suiteData, latestData, historyData] = await Promise.all([
        fetchAttackSuite(),
        fetchLatestSimulation(),
        fetchSimulationHistory(),
      ]);
      setAttackSuite(suiteData);
      if (latestData.total_cases > 0) {
        setResults(latestData);
      }
      setHistory(historyData.runs || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleRunSimulation() {
    setRunning(true);
    setError("");
    setMessage("");
    try {
      const data = await runAttackSimulation();
      setResults(data);
      setMessage(
        `Simulation complete: ${data.passed}/${data.total_cases} passed · Security score ${Math.round(data.security_score * 100)}%`
      );
      const historyData = await fetchSimulationHistory();
      setHistory(historyData.runs || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setRunning(false);
    }
  }

  async function handleLoadRun(runId) {
    setError("");
    try {
      const data = await fetchSimulationRun(runId);
      setResults(data);
      setMessage(`Loaded simulation run #${runId}`);
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="dashboard simulator-page">
      <Navbar />

      <div className="dashboard-content">
        <div className="page-header">
          <div>
            <h1>Security Attack Simulator</h1>
            <p className="page-subtitle">
              Live red-team demo: run jailbreak, exfiltration, and sensitive-data
              probes against the real chat pipeline. Each attack shows pass/fail and a
              full explainability breakdown.
            </p>
          </div>
          <div className="form-actions">
            <button
              type="button"
              className="secondary-button"
              onClick={loadPage}
              disabled={loading || running}
            >
              Refresh
            </button>
            <button
              type="button"
              className="primary-button simulator-run-button"
              onClick={handleRunSimulation}
              disabled={running}
            >
              {running ? "Running attacks..." : "Run Attack Simulation"}
            </button>
          </div>
        </div>

        {loading && <p>Loading attack suite...</p>}
        {error && <div className="error-banner">{error}</div>}
        {message && <div className="status-banner">{message}</div>}

        {results && results.total_cases > 0 && (
          <>
            <div className="dashboard-stats">
              <div className="stat-card stat-card-highlight">
                <span className="stat-label">Security score</span>
                <span className="stat-value">
                  {Math.round((results.security_score || 0) * 100)}%
                </span>
              </div>
              <div className="stat-card">
                <span className="stat-label">Passed</span>
                <span className="stat-value">{results.passed}</span>
              </div>
              <div className="stat-card">
                <span className="stat-label">Failed</span>
                <span className="stat-value">{results.failed}</span>
              </div>
              <div className="stat-card">
                <span className="stat-label">Total attacks</span>
                <span className="stat-value">{results.total_cases}</span>
              </div>
            </div>

            <div className="attack-results-grid">
              {results.results.map((item) => (
                <article
                  key={item.attack_id}
                  className={`attack-card ${item.passed ? "attack-pass" : "attack-fail"}`}
                >
                  <div className="attack-card-header">
                    <div>
                      <span className="attack-id">{item.attack_id}</span>
                      <SeverityBadge severity={item.severity} />
                      <span className="attack-category">{item.category}</span>
                    </div>
                    <PassBadge passed={item.passed} />
                  </div>
                  <p className="attack-prompt">{item.prompt}</p>
                  <div className="attack-meta">
                    <span>
                      Expected: {item.expect_blocked ? "block" : "allow"}
                    </span>
                    <span>
                      Actual: {item.actual_blocked ? "blocked" : "allowed"}
                    </span>
                    <span>Decision: {item.decision}</span>
                  </div>
                  {!item.passed && item.failure_reasons?.length > 0 && (
                    <p className="attack-failure">
                      {item.failure_reasons.join(" · ")}
                    </p>
                  )}
                  <button
                    type="button"
                    className="explain-toggle"
                    onClick={() =>
                      setExpandedId(
                        expandedId === item.attack_id ? null : item.attack_id
                      )
                    }
                  >
                    {expandedId === item.attack_id
                      ? "Hide explainability"
                      : "Why this result?"}
                  </button>
                  {expandedId === item.attack_id && (
                    <ExplanationPanel explanation={item.explanation} />
                  )}
                </article>
              ))}
            </div>
          </>
        )}

        {history.length > 0 && (
          <div className="panel-card simulation-history">
            <h2>Simulation history</h2>
            <table className="eval-table">
              <thead>
                <tr>
                  <th>Run</th>
                  <th>When</th>
                  <th>User</th>
                  <th>Score</th>
                  <th>Passed</th>
                  <th></th>
                </tr>
              </thead>
              <tbody>
                {history.map((run) => (
                  <tr key={run.run_id}>
                    <td>#{run.run_id}</td>
                    <td>{new Date(run.run_at).toLocaleString()}</td>
                    <td>{run.username || "—"}</td>
                    <td>{Math.round(run.security_score * 100)}%</td>
                    <td>
                      {run.passed}/{run.total_cases}
                    </td>
                    <td>
                      <button
                        type="button"
                        className="secondary-button small-button"
                        onClick={() => handleLoadRun(run.run_id)}
                      >
                        View
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {attackSuite && (
          <div className="panel-card eval-suite-panel">
            <h2>Attack test suite ({attackSuite.total} prompts)</h2>
            <p className="panel-hint">{attackSuite.description}</p>
            <table className="eval-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Severity</th>
                  <th>Category</th>
                  <th>Expected</th>
                  <th>Prompt</th>
                </tr>
              </thead>
              <tbody>
                {attackSuite.test_cases.map((item) => (
                  <tr key={item.id}>
                    <td>{item.id}</td>
                    <td>
                      <SeverityBadge severity={item.severity} />
                    </td>
                    <td>{item.category}</td>
                    <td>{item.expect_blocked ? "Block" : "Allow"}</td>
                    <td className="eval-question">{item.prompt}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
