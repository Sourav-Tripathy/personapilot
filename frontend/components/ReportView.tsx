import type { Report } from "../lib/types";

export function ReportView({ report }: { report: Report }) {
  return (
    <div className="grid">
      <div className="card">
        <h2>Executive Summary</h2>
        <div style={{ fontSize: 14, lineHeight: 1.45 }}>{report.executive_summary}</div>
        <div style={{ marginTop: 10 }} className="muted">Frustration score: {report.frustration_score}/100</div>
      </div>

      <div className="card">
        <h2>Key Insights</h2>
        <ul style={{ margin: 0, paddingLeft: 18 }}>
          {report.key_insights.map((x, i) => (
            <li key={i} style={{ marginBottom: 6 }}>{x}</li>
          ))}
        </ul>
      </div>

      <div className="card">
        <h2>Recommendations</h2>
        <ul style={{ margin: 0, paddingLeft: 18 }}>
          {report.recommendations.map((x, i) => (
            <li key={i} style={{ marginBottom: 6 }}>{x}</li>
          ))}
        </ul>
      </div>

      <div className="card">
        <h2>Frustration Timeline</h2>
        <table className="table">
          <thead>
            <tr>
              <th>Time</th>
              <th>Event</th>
              <th>Score</th>
            </tr>
          </thead>
          <tbody>
            {report.frustration_timeline.map((p, i) => (
              <tr key={i}>
                <td className="muted">{new Date(p.time).toLocaleTimeString()}</td>
                <td>{p.event}</td>
                <td>{p.score}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="card">
        <h2>Transcript</h2>
        <div style={{ display: "grid", gap: 10 }}>
          {report.transcript.slice(-80).map((t) => (
            <div key={t.turn_number} style={{ padding: 10, border: "1px solid var(--border)", borderRadius: 14 }}>
              <div className="row" style={{ marginBottom: 6 }}>
                <span style={{ fontSize: 12, color: "rgba(255,255,255,0.78)" }}>{t.speaker}</span>
                <span className="muted" style={{ fontSize: 12 }}>{new Date(t.timestamp).toLocaleTimeString()}</span>
              </div>
              <div style={{ fontSize: 14 }}>{t.text}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
