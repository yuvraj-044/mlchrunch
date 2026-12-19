import Link from "next/link";
import { SimpleHeader } from "@/components/SimpleHeader";

export default function NotFoundPage() {
  return (
    <div style={{ minHeight: "100dvh", display: "flex", flexDirection: "column" }}>
      <SimpleHeader ctaHref="/curriculum" ctaLabel="Browse curriculum" />
      <main style={{ maxWidth: 620, width: "100%", margin: "64px auto", padding: "0 20px" }}>
        <div className="card" style={{ padding: "28px 26px" }}>
          <span className="pill" style={{ marginBottom: 12 }}>404 — Not Found</span>
          <h1 style={{ margin: "0 0 10px", fontSize: 28, fontWeight: 800 }}>
            Page, topic, or lesson not found
          </h1>
          <p style={{ margin: "0 0 22px", fontSize: 13.5, color: "var(--mut)", lineHeight: 1.65 }}>
            That URL does not match any active curriculum topic, subtopic, lesson slug, or glossary entry in ByteML.
          </p>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 10 }}>
            <Link href="/" className="btn cta">
              Back to Welcome
            </Link>
            <Link href="/curriculum" className="btn ghost">
              Full Curriculum
            </Link>
            <Link href="/glossary" className="btn ghost">
              ML Glossary
            </Link>
          </div>
        </div>
      </main>
    </div>
  );
}
