import { SimpleHeader } from "@/components/SimpleHeader";

export default function PrivacyPage() {
  return (
    <div style={{ minHeight: "100dvh", display: "flex", flexDirection: "column" }}>
      <SimpleHeader ctaHref="/" ctaLabel="Back to the course" />
      <main style={{ maxWidth: 740, width: "100%", margin: "0 auto", padding: "36px 20px 64px", fontSize: 13, lineHeight: 1.7 }}>
        <h1 style={{ fontSize: 28, fontWeight: 800, marginBottom: 4 }}>Privacy policy</h1>
        <p style={{ color: "var(--mut)", fontSize: 12, marginBottom: 24 }}>Last updated December 19, 2026</p>
        <p>ByteML collects only the minimum data needed to operate your learning workspace and sync progress.</p>
        <h2 style={{ fontSize: 17, fontWeight: 800, marginTop: 22 }}>What we collect</h2>
        <ul>
          <li><b>Account:</b> email address, display name, and hashed password (or Supabase OAuth identity when configured).</li>
          <li><b>Learning data:</b> completed lesson slugs, study workspaces, uploaded dataset files, notes, and AI execution history.</li>
          <li><b>Payments:</b> Stripe Checkout reference and Pro entitlement status; card numbers are never stored by ByteML.</li>
        </ul>
        <h2 style={{ fontSize: 17, fontWeight: 800, marginTop: 22 }}>Data isolation</h2>
        <p>All workspaces, uploaded files, notes, and AI job histories are scoped strictly to your authenticated user ID.</p>
      </main>
    </div>
  );
}
