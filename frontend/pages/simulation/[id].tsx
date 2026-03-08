import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { Layout } from "../../components/Layout";
import { EventLog } from "../../components/EventLog";
import { FrustrationMeter } from "../../components/FrustrationMeter";
import { LiveTranscript } from "../../components/LiveTranscript";
import { api } from "../../lib/api";
import type { EventItem, SimulationDetail, TranscriptTurn } from "../../lib/types";
import { useRouter } from "next/router";

export default function SimulationLivePage() {
  const router = useRouter();
  const id = String(router.query.id || "");

  const [sim, setSim] = useState<SimulationDetail | null>(null);
  const [events, setEvents] = useState<EventItem[]>([]);
  const [turns, setTurns] = useState<TranscriptTurn[]>([]);
  const [error, setError] = useState<string | null>(null);

  const status = sim?.status;
  const frustration = sim?.live?.live_frustration_score ?? 0;

  const badgeClass = useMemo(() => {
    if (status === "running") return "badge badgeRunning";
    if (status === "completed") return "badge badgeCompleted";
    if (status === "failed") return "badge badgeFailed";
    return "badge";
  }, [status]);

  useEffect(() => {
    if (!id) return;
    let alive = true;
    async function tick() {
      try {
        const [s, e, t] = await Promise.all([api.getSimulation(id), api.getEvents(id), api.getTranscript(id)]);
        if (!alive) return;
        setSim(s);
        setEvents(e);
        setTurns(t);
        setError(null);
      } catch (err: any) {
        if (!alive) return;
        setError(err?.message || "Failed to load simulation");
      }
    }

    tick();
    const handle = setInterval(tick, 2000);
    return () => {
      alive = false;
      clearInterval(handle);
    };
  }, [id]);

  return (
    <Layout>
      <main style={{ marginTop: 18 }}>
        <div className="card" style={{ marginBottom: 14 }}>
          <div className="row" style={{ marginBottom: 10 }}>
            <div>
              <div className="muted" style={{ fontSize: 12 }}>Simulation</div>
              <div style={{ fontSize: 16, letterSpacing: 0.2 }}>{id}</div>
            </div>
            <div style={{ display: "flex", gap: 10, alignItems: "center" }}>
              <span className={badgeClass}>{status || "loading"}</span>
              <Link className="btn" href={id ? `/simulation/${id}/report` : "/"}>View Report</Link>
            </div>
          </div>
          <FrustrationMeter value={frustration} />
          {error ? <div style={{ marginTop: 10, color: "var(--bad)", fontSize: 12 }}>{error}</div> : null}
        </div>

        <div className="grid">
          <section className="card">
            <h2>Live Transcript</h2>
            <LiveTranscript turns={turns} />
          </section>
          <aside className="card">
            <h2>Event Log</h2>
            <EventLog events={events} />
          </aside>
        </div>
      </main>
    </Layout>
  );
}
