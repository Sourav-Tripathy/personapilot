import { useEffect, useState } from "react";
import { Layout } from "../../../components/Layout";
import { ReportView } from "../../../components/ReportView";
import { api } from "../../../lib/api";
import type { Report } from "../../../lib/types";
import { useRouter } from "next/router";

export default function ReportPage() {
  const router = useRouter();
  const id = String(router.query.id || "");
  const [report, setReport] = useState<Report | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!id) return;
    let alive = true;
    api
      .getReport(id)
      .then((r) => {
        if (!alive) return;
        setReport(r);
      })
      .catch((e: any) => {
        if (!alive) return;
        setError(e?.message || "Failed to load report");
      });
    return () => {
      alive = false;
    };
  }, [id]);

  return (
    <Layout>
      <main style={{ marginTop: 18 }}>
        {error ? <div className="card" style={{ color: "var(--bad)" }}>{error}</div> : null}
        {!report ? <div className="card" style={{ maxWidth: 700 }}>Loading report...</div> : <ReportView report={report} />}
      </main>
    </Layout>
  );
}
