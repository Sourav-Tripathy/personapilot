import Link from "next/link";
import type { SimulationListItem } from "../lib/types";

function badgeClass(status: SimulationListItem["status"]) {
  if (status === "running") return "badge badgeRunning";
  if (status === "completed") return "badge badgeCompleted";
  if (status === "failed") return "badge badgeFailed";
  return "badge";
}

export function SimulationList({ items }: { items: SimulationListItem[] }) {
  if (!items.length) {
    return <div className="muted">No simulations yet. Create one to get started.</div>;
  }

  return (
    <table className="table">
      <thead>
        <tr>
          <th>ID</th>
          <th>Scenario</th>
          <th>Target</th>
          <th>Status</th>
        </tr>
      </thead>
      <tbody>
        {items.map((s) => (
          <tr key={s.simulation_id}>
            <td>
              <Link href={`/simulation/${s.simulation_id}`}>{s.simulation_id}</Link>
            </td>
            <td>{s.scenario}</td>
            <td>
              <span className="muted">{s.target_type}:</span> {s.target_value}
            </td>
            <td>
              <span className={badgeClass(s.status)}>{s.status}</span>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
