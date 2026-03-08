import type { TranscriptTurn } from "../lib/types";

export function LiveTranscript({ turns }: { turns: TranscriptTurn[] }) {
  if (!turns.length) return <div className="muted">No transcript received yet.</div>;

  return (
    <div style={{ display: "grid", gap: 10 }}>
      {turns.slice(-40).map((t) => (
        <div key={t.turn_number} className="card" style={{ padding: 12, background: "rgba(255,255,255,0.05)" }}>
          <div className="row" style={{ marginBottom: 6 }}>
            <span style={{ fontSize: 12, color: "rgba(255,255,255,0.78)" }}>{t.speaker}</span>
            <span className="muted" style={{ fontSize: 12 }}>{new Date(t.timestamp).toLocaleTimeString()}</span>
          </div>
          <div style={{ fontSize: 14, lineHeight: 1.35 }}>{t.text}</div>
        </div>
      ))}
    </div>
  );
}
