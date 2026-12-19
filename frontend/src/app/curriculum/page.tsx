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
        <nav aria-label="Breadcrumb" style={{ fontSize: 12, color: "var(--mut)", marginBottom: 8 }}>
          <Link href="/" style={{ color: "var(--acc)", textDecoration: "underline" }}>Learn</Link> / Curriculum
        </nav>
        <h1 style={{ margin: "0 0 8px", fontSize: 30, fontWeight: 800 }}>The ByteML curriculum</h1>
        <p style={{ margin: "0 0 20px", fontSize: 13, color: "var(--mut)", lineHeight: 1.6 }}>
          {data.total_lessons} short animated lessons across {mainParts.length} parts, from regression basics to LLMs, CUDA kernels, and ML system design. Intro and Regression Basics ({data.free_lessons} lessons) are free.
        </p>

        {data.account.signed_in && data.progress && (
          <section
            aria-label="Overall curriculum progress"
            style={{
              background: "var(--panel)",
              border: "1.5px solid var(--ink)",
              borderRadius: 12,
              padding: "14px 16px",
              marginBottom: 22,
              display: "flex",
              flexWrap: "wrap",
              alignItems: "center",
              justifyContent: "space-between",
              gap: 12,
            }}
          >
            <div>
              <div style={{ fontSize: 12, fontWeight: 800 }}>
                Overall Progress: {data.progress.completed_count} / {data.progress.total_lessons} lessons ({data.progress.overall_percent}%)
              </div>
              <div style={{ fontSize: 12, color: "var(--mut)", marginTop: 3 }}>
                Quizzes solved: <b>{data.progress.quiz_summary.solved_count}</b> / {data.progress.quiz_summary.total_exercises}
                {data.progress.last_visited && (
                  <>
                    {" · "}Last visited: <Link href={`/learn/${data.progress.last_visited.slug}?step=${data.progress.last_visited.step}`} style={{ color: "var(--acc)" }}>{data.progress.last_visited.title} (Step {data.progress.last_visited.step})</Link>
                  </>
                )}
              </div>
            </div>
            {data.progress.resume_target && (
              <Link
                href={`/learn/${data.progress.resume_target.slug}${data.progress.resume_target.step > 1 ? `?step=${data.progress.resume_target.step}` : ""}`}
                className="btn small"
              >
                {data.progress.resume_target.reason === "last_visited" ? "Resume" : "Continue"}: {data.progress.resume_target.title} →
              </Link>
            )}
          </section>
        )}

        <div style={{ display: "flex", flexWrap: "wrap", gap: 8, marginBottom: 32 }}>
          {introPart && (
            <Link href={`/curriculum/${introPart.part_slug}`} className="pill g">
              {introPart.part_title}
              {introPart.progress && introPart.progress.total_count > 0 ? ` (${introPart.progress.completed_count}/${introPart.progress.total_count})` : ""}
            </Link>
          )}
          {mainParts.map((p) => (
            <Link key={p.part_slug} href={`/curriculum/${p.part_slug}`} className="pill">
              {p.part_title}
              {p.progress && p.progress.completed_count > 0 ? ` · ${p.progress.percent}%` : ""}
            </Link>
          ))}
        </div>

        {introPart && (
          <section style={{ marginBottom: 34 }}>
            <div style={{ display: "flex", alignItems: "baseline", justifyContent: "space-between", gap: 12, flexWrap: "wrap", marginBottom: 12 }}>
              <h2 style={{ fontSize: 18, fontWeight: 800, margin: 0 }}>
                <Link href={`/curriculum/${introPart.part_slug}`}>Intro (free)</Link>
              </h2>
              {introPart.progress && (
                <span className="pill">
                  {introPart.progress.completed_count}/{introPart.progress.total_count} · {introPart.progress.percent}%
                </span>
              )}
            </div>
            <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
              {introPart.lessons
                .filter((l) => l.slug !== "welcome")
                .map((l) => (
                  <div key={l.slug} style={{ borderBottom: "1px dashed var(--line)", paddingBottom: 10 }}>
                    <Link href={`/learn/${l.slug}`} style={{ color: "var(--acc)", fontWeight: 700, fontSize: 14 }}>
                      {l.title}
                    </Link>
                    <span className="pill g" style={{ marginLeft: 8 }}>Free</span>
                    {l.completed && <span className="pill g" style={{ marginLeft: 6 }}>✓ Done</span>}
                    {l.quiz_status && l.quiz_status.solved > 0 && (
                      <span className="pill" style={{ marginLeft: 6 }}>Quiz {l.quiz_status.solved}/{l.quiz_status.total}</span>
                    )}
                    <div style={{ fontSize: 12, color: "var(--mut)", marginTop: 4 }}>{l.summary}</div>
                  </div>
                ))}
            </div>
          </section>
        )}

        {mainParts.map((part) => {
          const chapters: Array<{ name: string | null; slug: string | null; lessons: typeof part.lessons }> = [];
          for (const les of part.lessons) {
            const last = chapters[chapters.length - 1];
            if (!last || last.name !== les.chapter_title) chapters.push({ name: les.chapter_title, slug: les.chapter_slug ?? null, lessons: [les] });
            else last.lessons.push(les);
          }

          return (
            <section key={part.part_slug} style={{ marginBottom: 36 }}>
              <div style={{ display: "flex", alignItems: "baseline", justifyContent: "space-between", gap: 12, flexWrap: "wrap", marginBottom: 6 }}>
                <h2 style={{ fontSize: 20, fontWeight: 800, margin: 0 }}>
                  <Link href={`/curriculum/${part.part_slug}`}>{part.part_title}</Link>
                </h2>
                <span style={{ fontSize: 12, color: "var(--mut)" }}>
                  {part.progress ? `${part.progress.completed_count}/${part.progress.total_count} (${part.progress.percent}%) · ` : `${part.lessons.length} lessons`}
                  {part.subtopics_count ? `${part.subtopics_count} subtopics` : ""}
                </span>
              </div>
              {(part.summary || part.introduction) && (
                <p style={{ margin: "0 0 12px", fontSize: 12.5, color: "var(--mut)", lineHeight: 1.55 }}>
                  {part.summary || part.introduction}
                </p>
              )}
              {chapters.map((ch) => (
                <div key={ch.name ?? "root"} style={{ marginBottom: 16 }}>
                  {ch.name && (
                    <h3 style={{ fontSize: 14, fontWeight: 700, color: "var(--mut)", margin: "10px 0" }}>
                      {ch.slug ? (
                        <Link href={`/curriculum/${part.part_slug}/${ch.slug}`} style={{ color: "var(--ink)" }}>
                          {ch.name}
                        </Link>
                      ) : (
                        ch.name
                      )}
                    </h3>
                  )}
                  <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
                    {ch.lessons.map((l) => (
                      <div key={l.slug} style={{ borderBottom: "1px dashed var(--line)", paddingBottom: 10 }}>
                        <Link href={`/learn/${l.slug}`} style={{ color: "var(--acc)", fontWeight: 700, fontSize: 14 }}>
                          {l.title}
                        </Link>
                        {l.is_free && <span className="pill g" style={{ marginLeft: 8 }}>Free</span>}
                        {l.completed && <span className="pill g" style={{ marginLeft: 6 }}>✓ Done</span>}
                        {l.quiz_status && l.quiz_status.solved > 0 && (
                          <span className="pill" style={{ marginLeft: 6 }}>Quiz {l.quiz_status.solved}/{l.quiz_status.total}</span>
                        )}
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
