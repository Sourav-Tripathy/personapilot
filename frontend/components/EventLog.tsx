import type { EventItem } from "../lib/types";

export function EventLog({ events }: { events: EventItem[] }) {
  if (!events.length) return <div className="muted">No events yet.</div>;
  return (
    <div style={{ display: "grid", gap: 8 }}>
      {events.slice(-30).map((e) => (
        <div key={e.sequence_number} className="card" style={{ padding: 10, background: "rgba(255,255,255,0.05)" }}>
          <div className="row">
            <span style={{ fontSize: 12 }}>{e.event_type}</span>
            <span className="muted" style={{ fontSize: 12 }}>{new Date(e.timestamp).toLocaleTimeString()}</span>
          </div>
          <div className="muted" style={{ fontSize: 12, marginTop: 6, overflowWrap: "anywhere" }}>
            {JSON.stringify(e.data)}
          </div>
        </div>
      ))}
    </div>
  );
}
