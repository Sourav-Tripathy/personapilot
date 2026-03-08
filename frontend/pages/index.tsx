import Link from "next/link";
import { Layout } from "../components/Layout";
import { SimulationList } from "../components/SimulationList";
import { api } from "../lib/api";
import type { SimulationListItem } from "../lib/types";
import { useEffect, useState } from "react";

export default function Dashboard() {
  const [items, setItems] = useState<SimulationListItem[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .listSimulations(50)
      .then(setItems)
      .catch((e: any) => setError(e?.message || "Failed to load"));
  }, []);

  const total = items.length;
  const completed = items.filter((s) => s.status === "completed").length;
  const running = items.filter((s) => s.status === "running").length;

  return (
    <Layout>
      <main className="grid" style={{ marginTop: 18 }}>
        <section className="card">
          <div className="row" style={{ marginBottom: 10 }}>
            <h2 style={{ margin: 0 }}>Simulations</h2>
            <Link className="btn btnPrimary" href="/simulate">New Simulation</Link>
          </div>
          {error ? <div style={{ color: "var(--bad)", fontSize: 12, marginBottom: 10 }}>{error}</div> : null}
          <SimulationList items={items} />
        </section>

        <aside className="card">
          <h2>Quick Stats</h2>
          <div style={{ display: "grid", gap: 10 }}>
            <div className="row"><span className="muted">Total runs</span><span>{total}</span></div>
            <div className="row"><span className="muted">Running</span><span>{running}</span></div>
            <div className="row"><span className="muted">Completed</span><span>{completed}</span></div>
            <div className="muted" style={{ fontSize: 12, lineHeight: 1.4, marginTop: 8 }}>
              Note: If Bolna is not configured, backend runs in mock mode (so you can validate DB + UI flows).
            </div>
          </div>
        </aside>
      </main>
    </Layout>
  );
}
