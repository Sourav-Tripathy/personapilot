export function FrustrationMeter({ value }: { value: number }) {
  const v = Math.max(0, Math.min(100, value));
  return (
    <div>
      <div className="row" style={{ marginBottom: 8 }}>
        <div style={{ fontSize: 13 }}>Frustration</div>
        <div className="muted" style={{ fontSize: 13 }}>{v}/100</div>
      </div>
      <div className="meter">
        <div className="meterFill" style={{ width: `${v}%` }} />
      </div>
    </div>
  );
}
