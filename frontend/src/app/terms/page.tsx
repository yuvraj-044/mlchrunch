import { SimpleHeader } from "@/components/SimpleHeader";

export default function TermsPage() {
  return (
    <div style={{ minHeight: "100dvh", display: "flex", flexDirection: "column" }}>
      <SimpleHeader ctaHref="/" ctaLabel="Back to the course" />
      <main style={{ maxWidth: 740, width: "100%", margin: "0 auto", padding: "36px 20px 64px", fontSize: 13, lineHeight: 1.7 }}>
        <h1 style={{ fontSize: 28, fontWeight: 800, marginBottom: 4 }}>Terms of service</h1>
        <p style={{ color: "var(--mut)", fontSize: 12, marginBottom: 24 }}>Last updated December 19, 2026</p>
        <h2 style={{ fontSize: 17, fontWeight: 800 }}>The service</h2>
        <p>ByteML provides interactive animated lessons, a searchable ML glossary, dataset profiling workspaces, and AI study tutoring.</p>
        <h2 style={{ fontSize: 17, fontWeight: 800, marginTop: 22 }}>Lifetime access</h2>
        <p>Lifetime Pro is a single one-time payment granting access to all 110 lessons and future curriculum updates with no recurring subscription.</p>
        <h2 style={{ fontSize: 17, fontWeight: 800, marginTop: 22 }}>Acceptable use</h2>
        <p>Do not upload sensitive personally identifiable data or attempt unauthorized access to other users&apos; workspaces.</p>
      </main>
    </div>
  );
}
