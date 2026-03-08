import Link from "next/link";
import type { ReactNode } from "react";

export function Layout({ children }: { children: ReactNode }) {
  return (
    <div className="container">
      <div className="topbar">
        <div className="brand">
          <strong>PersonaPilot</strong>
          <span>Sneha Bansal (Impatient VP) simulator</span>
        </div>
        <div style={{ display: "flex", gap: 10 }}>
          <Link className="btn" href="/">Dashboard</Link>
          <Link className="btn btnPrimary" href="/simulate">New Simulation</Link>
        </div>
      </div>
      {children}
    </div>
  );
}
