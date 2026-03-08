import { useState } from "react";
import { useRouter } from "next/router";
import { api } from "../lib/api";

export function CreateForm() {
  const router = useRouter();
  const [targetType, setTargetType] = useState<"phone" | "url">("phone");
  const [targetValue, setTargetValue] = useState("");
  const [scenario, setScenario] = useState<"sales_demo" | "support_call" | "onboarding">("sales_demo");
  const [notes, setNotes] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const res = await api.createSimulation({
        target_type: targetType,
        target_value: targetValue,
        scenario,
        notes: notes || undefined,
      });
      router.push(`/simulation/${res.simulation_id}`);
    } catch (err: any) {
      setError(err?.message || "Failed to create simulation");
    } finally {
      setLoading(false);
    }
  }

  return (
    <form onSubmit={onSubmit}>
      <div className="field">
        <label>Target Type</label>
        <select value={targetType} onChange={(e) => setTargetType(e.target.value as any)}>
          <option value="phone">Phone</option>
          <option value="url">URL</option>
        </select>
      </div>

      <div className="field">
        <label>Target Value</label>
        <input
          value={targetValue}
          onChange={(e) => setTargetValue(e.target.value)}
          placeholder={targetType === "phone" ? "+91-98765-43210" : "https://example.com"}
          required
        />
      </div>

      <div className="field">
        <label>Scenario</label>
        <select value={scenario} onChange={(e) => setScenario(e.target.value as any)}>
          <option value="sales_demo">Sales Demo</option>
          <option value="support_call">Support Call</option>
          <option value="onboarding">Onboarding</option>
        </select>
      </div>

      <div className="field">
        <label>Notes</label>
        <textarea
          value={notes}
          onChange={(e) => setNotes(e.target.value)}
          rows={4}
          placeholder="Optional context for this simulation"
        />
      </div>

      {error ? <div className="muted" style={{ color: "var(--bad)", marginBottom: 10 }}>{error}</div> : null}

      <button className="btn btnPrimary" disabled={loading} type="submit">
        {loading ? "Deploying..." : "Deploy Sneha"}
      </button>
    </form>
  );
}
