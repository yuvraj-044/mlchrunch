import Link from "next/link";
import { SimpleHeader } from "@/components/SimpleHeader";
import { serverApiFetch } from "@/lib/server-api";
import type { CurriculumResponse } from "@/lib/types";

export const dynamic = "force-dynamic";

export default async function CurriculumPage() {
  const data = await serverApiFetch<CurriculumResponse>("/api/v1/curriculum");
  const mainParts = data.parts.filter((p) => p.part_slug !== "intro");
  const introPart = data.parts.find((p) => p.part_slug === "intro");

  return (
    <div style={{ minHeight: "100dvh", display: "flex", flexDirection: "column" }}>
      <SimpleHeader />
      <main style={{ maxWidth: 940, width: "100%", margin: "0 auto", padding: "32px 20px 64px" }}>
        <h1 style={{ margin: "0 0 8px", fontSize: 30, fontWeight: 800 }}>The ByteML curriculum</h1>
        <p style={{ margin: "0 0 20px", fontSize: 13, color: "var(--mut)", lineHeight: 1.6 }}>
          {data.total_lessons} short animated lessons across {mainParts.length} parts, from regression basics to LLMs, CUDA kernels, and ML system design. Intro and Regression Basics ({data.free_lessons} lessons) are free.
        </p>

        <div style={{ display: "flex", flexWrap: "wrap", gap: 8, marginBottom: 32 }}>
          {mainParts.map((p) => (
            <Link key={p.part_slug} href={`/curriculum/${p.part_slug}`} className="pill">
              {p.part_title}
            </Link>
          ))}
        </div>

        {introPart && (
          <section style={{ marginBottom: 34 }}>
            <h2 style={{ fontSize: 18, fontWeight: 800, marginBottom: 12 }}>Intro (free)</h2>
            <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
              {introPart.lessons
                .filter((l) => l.slug !== "welcome")
                .map((l) => (
                  <div key={l.slug} style={{ borderBottom: "1px dashed var(--line)", paddingBottom: 10 }}>
                    <Link href={`/learn/${l.slug}`} style={{ color: "var(--acc)", fontWeight: 700, fontSize: 14 }}>
                      {l.title}
                    </Link>
                    <span className="pill g" style={{ marginLeft: 8 }}>Free</span>
                    <div style={{ fontSize: 12, color: "var(--mut)", marginTop: 4 }}>{l.summary}</div>
                  </div>
                ))}
            </div>
          </section>
        )}

        {mainParts.map((part) => {
          const chapters: Array<{ name: string | null; lessons: typeof part.lessons }> = [];
          for (const les of part.lessons) {
            const last = chapters[chapters.length - 1];
            if (!last || last.name !== les.chapter_title) chapters.push({ name: les.chapter_title, lessons: [les] });
            else last.lessons.push(les);
          }

          return (
            <section key={part.part_slug} style={{ marginBottom: 34 }}>
              <h2 style={{ fontSize: 20, fontWeight: 800, marginBottom: 12 }}>
                <Link href={`/curriculum/${part.part_slug}`}>{part.part_title}</Link>
              </h2>
              {chapters.map((ch) => (
                <div key={ch.name ?? "root"} style={{ marginBottom: 16 }}>
                  {ch.name && <h3 style={{ fontSize: 14, fontWeight: 700, color: "var(--mut)", margin: "10px 0" }}>{ch.name}</h3>}
                  <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
                    {ch.lessons.map((l) => (
                      <div key={l.slug} style={{ borderBottom: "1px dashed var(--line)", paddingBottom: 10 }}>
                        <Link href={`/learn/${l.slug}`} style={{ color: "var(--acc)", fontWeight: 700, fontSize: 14 }}>
                          {l.title}
                        </Link>
                        {l.is_free && <span className="pill g" style={{ marginLeft: 8 }}>Free</span>}
                        <div style={{ fontSize: 12, color: "var(--mut)", marginTop: 4 }}>{l.summary}</div>
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </section>
          );
        })}
      </main>
    </div>
  );
}
