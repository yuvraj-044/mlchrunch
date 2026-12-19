import Link from "next/link";
import { notFound } from "next/navigation";
import { SimpleHeader } from "@/components/SimpleHeader";
import { serverApiFetch } from "@/lib/server-api";
import type { GlossaryTerm } from "@/lib/types";

export const dynamic = "force-dynamic";

interface GlossaryLetterResponse {
  letter: string;
  letters: Array<{ letter: string; count: number }>;
  terms: GlossaryTerm[];
}

export default async function GlossaryLetterPage({ params }: { params: Promise<{ letter: string }> }) {
  const { letter } = await params;
  const data = await serverApiFetch<GlossaryLetterResponse>(`/api/v1/glossary/${encodeURIComponent(letter)}`).catch(() => null);
  if (!data) notFound();

  return (
    <div style={{ minHeight: "100dvh", display: "flex", flexDirection: "column" }}>
      <SimpleHeader />
      <main style={{ maxWidth: 900, width: "100%", margin: "0 auto", padding: "32px 20px 64px" }}>
        <div style={{ fontSize: 12, color: "var(--mut)", marginBottom: 8 }}>
          <Link href="/glossary" style={{ color: "var(--acc)", textDecoration: "underline" }}>ML glossary</Link> /{" "}
          <span style={{ textTransform: "uppercase" }}>{data.letter}</span>
        </div>
        <h1 style={{ margin: "0 0 16px", fontSize: 28, fontWeight: 800 }}>
          ML glossary: <span style={{ textTransform: "uppercase" }}>{data.letter}</span>
        </h1>

        <div style={{ display: "flex", flexWrap: "wrap", gap: 6, marginBottom: 28 }}>
          {data.letters.map((lt) => (
            <Link key={lt.letter} href={`/glossary/${lt.letter}`} className={`pill ${lt.letter === data.letter ? "g" : ""}`}>
              <span style={{ textTransform: "uppercase" }}>{lt.letter}</span>
              <span style={{ color: "var(--mut)" }}>{lt.count}</span>
            </Link>
          ))}
        </div>

        <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
          {data.terms.length === 0 ? (
            <p style={{ color: "var(--mut)" }}>No terms in this letter group.</p>
          ) : (
            data.terms.map((t) => (
              <article key={t.slug} id={t.slug} style={{ borderBottom: "1px dashed var(--line)", paddingBottom: 14 }}>
                <h2 style={{ margin: "0 0 6px", fontSize: 16, fontWeight: 800 }}>{t.term}</h2>
                <p style={{ margin: 0, fontSize: 13, lineHeight: 1.6 }}>{t.definition}</p>
                {t.related_lesson_slug && (
                  <Link href={`/learn/${t.related_lesson_slug}`} style={{ display: "inline-block", marginTop: 6, fontSize: 11, color: "var(--acc)" }}>
                    Related lesson →
                  </Link>
                )}
              </article>
            ))
          )}
        </div>
      </main>
    </div>
  );
}
