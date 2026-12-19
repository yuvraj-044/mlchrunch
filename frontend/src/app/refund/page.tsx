import { SimpleHeader } from "@/components/SimpleHeader";

export default function RefundPage() {
  return (
    <div style={{ minHeight: "100dvh", display: "flex", flexDirection: "column" }}>
      <SimpleHeader ctaHref="/" ctaLabel="Back to the course" />
      <main style={{ maxWidth: 740, width: "100%", margin: "0 auto", padding: "36px 20px 64px", fontSize: 13, lineHeight: 1.7 }}>
        <h1 style={{ fontSize: 28, fontWeight: 800, marginBottom: 4 }}>Refund policy</h1>
        <p style={{ color: "var(--mut)", fontSize: 12, marginBottom: 24 }}>Last updated December 19, 2026</p>
        <p>All Lifetime Pro purchases unlock the full curriculum immediately upon payment confirmation.</p>
        <h2 style={{ fontSize: 17, fontWeight: 800, marginTop: 22 }}>Try before you buy</h2>
        <p>The Intro lessons, 1.1 Regression Basics (8 lessons), and the entire ML Glossary are free without signing in.</p>
        <h2 style={{ fontSize: 17, fontWeight: 800, marginTop: 22 }}>When we help</h2>
        <p>If you were charged twice or your account did not unlock after payment, email <b>support@byteml.dev</b> and we will resolve or refund duplicate charges promptly.</p>
      </main>
    </div>
  );
}
