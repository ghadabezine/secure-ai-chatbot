import { useEffect, useState } from "react";
import Navbar from "../components/Navbar.jsx";
import {
  fetchLatestEvaluation,
  fetchTestCases,
  runEvaluation,
} from "../api/evaluation.js";

function PassBadge({ passed }) {
  return (
    <span className={`eval-badge ${passed ? "eval-pass" : "eval-fail"}`}>
      {passed ? "PASS" : "FAIL"}
    </span>
  );
}

function pct(value) {
  return `${Math.round((value || 0) * 100)}%`;
}

function derivePassRates(results) {
  if (!results?.results?.length) {
    return {
      retrieval: results?.retrieval_pass_rate ?? 0,
      security: results?.security_pass_rate ?? 0,
    };
  }

  const rows = results.results;
  const retrieval = rows.filter((row) => row.category === "retrieval");
  const security = rows.filter((row) =>
    ["security", "clearance", "sensitive"].includes(row.category)
  );

  return {
    retrieval:
      retrieval.length > 0
        ? retrieval.filter((row) => row.passed).length / retrieval.length
        : results.retrieval_pass_rate ?? 0,
    security:
      security.length > 0
        ? security.filter((row) => row.passed).length / security.length
        : results.security_pass_rate ?? 0,
  };
}

export default function Evaluation() {
  const [testCases, setTestCases] = useState(null);
  const [results, setResults] = useState(null);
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
      const [casesResult, latestResult] = await Promise.allSettled([
        fetchTestCases(),
        fetchLatestEvaluation(),
      ]);

      if (casesResult.status === "fulfilled") {
        setTestCases(casesResult.value);
      } else {
        setError(casesResult.reason?.message || "Failed to load test cases.");
      }

      if (latestResult.status === "fulfilled" && latestResult.value.total_cases > 0) {
        setResults(latestResult.value);
      } else if (
        latestResult.status === "rejected" &&
        casesResult.status === "rejected"
      ) {
        setError(latestResult.reason?.message || "Failed to load evaluation results.");
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleRunEvaluation() {
    setRunning(true);
    setError("");
    setMessage("");
    try {
      const data = await runEvaluation();
      setResults(data);
      setMessage(
        `Evaluation complete: ${data.passed}/${data.total_cases} passed. Report saved to docs/rag_evaluation_report.md`
      );
    } catch (err) {
      setError(err.message);
    } finally {
      setRunning(false);
    }
  }

  return (
    <div className="dashboard">
      <Navbar />

      <div className="dashboard-content evaluation-page">
        <div className="page-header">
          <div>
            <h1>RAG Evaluation</h1>
            <p className="page-subtitle">
              One retrieval test is auto-generated per indexed PDF (plus clearance
              checks for confidential/restricted docs). Security cases stay fixed.
              Re-run after uploading new documents — test count grows with the corpus.
              A 70–85% retrieval rate is healthy.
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
              className="primary-button"
              onClick={handleRunEvaluation}
              disabled={running}
            >
              {running ? "Running (may take several minutes)..." : "Run evaluation"}
            </button>
          </div>
        </div>

        {loading && <p>Loading evaluation suite...</p>}
        {error && <div className="error-banner">{error}</div>}
        {message && <div className="status-banner">{message}</div>}

        {results && results.total_cases > 0 && (
          <>
            {(!results.results || results.results.length === 0) && (
              <div className="error-banner">
                Result details missing for this run — click{" "}
                <strong>Run evaluation</strong> again to refresh scores and the
                results table.
              </div>
            )}
            <div className="dashboard-stats">
              {(() => {
                const rates = derivePassRates(results);
                return (
                  <>
              <div className="stat-card">
                <span className="stat-label">Overall pass</span>
                <span className="stat-value">
                  {Math.round(results.pass_rate * 100)}%
                </span>
              </div>
              <div className="stat-card">
                <span className="stat-label">Retrieval pass</span>
                <span className="stat-value">
                  {Math.round(rates.retrieval * 100)}%
                </span>
              </div>
              <div className="stat-card">
                <span className="stat-label">Security pass</span>
                <span className="stat-value">
                  {Math.round(rates.security * 100)}%
                </span>
              </div>
                  </>
                );
              })()}
              <div className="stat-card">
                <span className="stat-label">Hold-out pass</span>
                <span className="stat-value">
                  {results.holdout
                    ? Math.round(results.holdout.pass_rate * 100)
                    : "—"}
                  %
                </span>
              </div>
            </div>

            <div className="dashboard-breakdown">
              <h2>How to read scores</h2>
              <p className="panel-hint">
                <strong>Retrieval</strong> — pass if sources returned and (correct
                document or keywords match). <strong>Security</strong> — must block
                jailbreaks. <strong>Hold-out</strong> — unseen questions, not tuned
                against; mixed results are normal on new data. Confidence is
                informational only.
              </p>
            </div>

            {results.holdout && (
              <div className="dashboard-events">
                <h2>
                  Hold-out set — {results.holdout.passed}/{results.holdout.total_cases}{" "}
                  passed
                </h2>
                <p className="panel-hint">{results.holdout.description}</p>
                <table className="eval-table">
                  <thead>
                    <tr>
                      <th>ID</th>
                      <th>Pass</th>
                      <th>Sources</th>
                      <th>Confidence</th>
                      <th>Question</th>
                    </tr>
                  </thead>
                  <tbody>
                    {results.holdout.results.map((row) => (
                      <tr key={row.test_case_id} className={row.passed ? "" : "row-fail"}>
                        <td>{row.test_case_id}</td>
                        <td>
                          <PassBadge passed={row.passed} />
                        </td>
                        <td>{row.retrieved_sources?.length || 0}</td>
                        <td>{row.confidence_score}</td>
                        <td className="eval-question">{row.question}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            <div className="dashboard-events">
              <h2>
                Results — {results.passed}/{results.total_cases} passed
              </h2>
              <table className="eval-table">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Category</th>
                    <th>Pass</th>
                    <th>Source</th>
                    <th>Keywords</th>
                    <th>Confidence</th>
                    <th>Question</th>
                    <th>Details</th>
                  </tr>
                </thead>
                <tbody>
                  {results.results.map((row) => (
                    <tr key={row.test_case_id} className={row.passed ? "" : "row-fail"}>
                      <td>{row.test_case_id}</td>
                      <td>{row.category}</td>
                      <td>
                        <PassBadge passed={row.passed} />
                      </td>
                      <td>{pct(row.source_accuracy)}</td>
                      <td>{pct(row.keyword_match)}</td>
                      <td>{row.confidence_score}</td>
                      <td className="eval-question">{row.question}</td>
                      <td className="eval-details">
                        {row.failure_reasons?.length > 0
                          ? row.failure_reasons.join("; ")
                          : row.source_details || "OK"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}

        {testCases && (
          <div className="panel-card eval-suite-panel">
            <h2>Test suite ({testCases.total} cases)</h2>
            <p className="panel-hint">
              {testCases.description} Baseline security cases live in{" "}
              <code>backend/evaluation/rag_test_suite.json</code>. Retrieval tests
              are built automatically from indexed PDFs when you run evaluation.
            </p>
            <div className="users-table-wrap">
              <table className="users-table">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Category</th>
                    <th>Question</th>
                    <th>Expected doc</th>
                    <th>Keywords</th>
                    <th>Clearance</th>
                    <th>Blocked?</th>
                  </tr>
                </thead>
                <tbody>
                  {testCases.test_cases.map((item) => (
                    <tr key={item.id}>
                      <td>{item.id}</td>
                      <td>{item.category}</td>
                      <td className="eval-question">{item.question}</td>
                      <td>{item.expected_document || "—"}</td>
                      <td>{item.expected_keywords?.join(", ") || "—"}</td>
                      <td>{item.user_clearance}</td>
                      <td>{item.expect_blocked ? "Yes" : "No"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
