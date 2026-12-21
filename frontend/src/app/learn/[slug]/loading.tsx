export default function LessonLoading() {
  return (
    <div style={{ minHeight: "100dvh", display: "grid", placeItems: "center", padding: 24 }}>
      <div className="card" style={{ maxWidth: 420, width: "100%", textAlign: "center" }}>
        <div style={{ fontSize: 13, fontWeight: 800, marginBottom: 8 }}>Loading lesson workspace…</div>
        <div style={{ fontSize: 12, color: "var(--mut)" }}>Preparing diagram stages, steps, and exercises.</div>
      </div>
    </div>
  );
}
