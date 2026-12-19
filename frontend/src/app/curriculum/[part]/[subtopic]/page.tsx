import Link from "next/link";
import { notFound } from "next/navigation";
import { SimpleHeader } from "@/components/SimpleHeader";
import { serverApiFetch } from "@/lib/server-api";
import type { SubtopicDetailResponse } from "@/lib/types";

export const dynamic = "force-dynamic";

export default async function CurriculumSubtopicPage({
  params,
}: {
  params: Promise<{ part: string; subtopic: string }>;
}) {
  const { part, subtopic } = await params;
  const data = await serverApiFetch<SubtopicDetailResponse>(
    `/api/v1/curriculum/${encodeURIComponent(part)}/${encodeURIComponent(subtopic)}`
  ).catch(() => null);
  if (!data) notFound();

  return (
    <div style={{ minHeight: "100dvh", display: "flex", flexDirection: "column" }}>
      <SimpleHeader />
      <main style={{ maxWidth: 900, width: "100%", margin: "0 auto", padding: "32px 20px 64px" }}>
        <nav aria-label="Breadcrumb" style={{ fontSize: 12, color: "var(--mut)", marginBottom: 10, display: "flex", flexWrap: "wrap", gap: 6, alignItems: "center" }}>
          <Link href="/curriculum" style={{ color: "var(--acc)", textDecoration: "underline" }}>
            Curriculum
          </Link>
          <span>/</span>
          <Link href={`/curriculum/${data.part_slug}`} style={{ color: "var(--acc)", textDecoration: "underline" }}>
            {data.part_title}
          </Link>
          <span>/</span>
          <span>{data.subtopic.title}</span>
        </nav>

        <h1 style={{ margin: "0 0 8px", fontSize: 28, fontWeight: 800 }}>{data.subtopic.title}</h1>
        {data.subtopic.description && (
          <p style={{ margin: "0 0 18px", fontSize: 14, color: "var(--ink)", lineHeight: 1.65 }}>
            {data.subtopic.description}
          </p>
        )}
        <div style={{ display: "flex", flexWrap: "wrap", gap: 8, marginBottom: 26 }}>
          {data.progress && (
            <span className={`pill ${data.progress.completed_count === data.progress.total_count && data.progress.total_count > 0 ? "g" : ""}`}>
              Progress: {data.progress.completed_count}/{data.progress.total_count} ({data.progress.percent}%)
            </span>
          )}
          <span className="pill">{data.lessons.length} lessons</span>
          <span className="pill g">{data.lessons.filter((l) => l.is_free).length} free</span>
          <Link href={`/curriculum/${data.part_slug}`} className="pill" style={{ color: "var(--acc)" }}>
            ← All subtopics in {data.part_title}
          </Link>
        </div>

        <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
          {data.lessons.map((l, idx) => (
            <article key={l.slug} style={{ borderBottom: "1px dashed var(--line)", paddingBottom: 16 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
                <span style={{ fontSize: 12, fontWeight: 800, color: "var(--mut)" }}>
                  {String(idx + 1).padStart(2, "0")}
                </span>
                <Link href={`/learn/${l.slug}`} style={{ fontSize: 16, fontWeight: 800, color: "var(--acc)" }}>
                  {l.title}
                </Link>
                {l.is_free && <span className="pill g">Free</span>}
                {l.completed && <span className="pill g">✓ Done</span>}
                {l.quiz_status && l.quiz_status.solved > 0 && (
                  <span className="pill">Quiz {l.quiz_status.solved}/{l.quiz_status.total}</span>
                )}
                <span className="pill">{l.duration_minutes} min</span>
                <span className="pill">{l.difficulty}</span>
              </div>
              <p style={{ margin: "6px 0 8px", fontSize: 12.5, color: "var(--mut)", lineHeight: 1.5 }}>{l.summary}</p>
              <ul style={{ margin: "0 0 8px", paddingLeft: 18, fontSize: 12, lineHeight: 1.5 }}>
                {l.learn_outcomes.map((o, oIdx) => (
                  <li key={oIdx}>{o}</li>
                ))}
              </ul>
              <div style={{ fontSize: 11, color: "var(--mut)" }}>
                {l.step_titles.length} steps: {l.step_titles.join(" · ")}
              </div>
            </article>
          ))}
        </div>

        {(data.prev_subtopic || data.next_subtopic) && (
          <nav
            aria-label="Subtopic navigation"
            style={{
              marginTop: 28,
              paddingTop: 18,
              borderTop: "1px solid var(--line)",
              display: "flex",
              justifyContent: "space-between",
              flexWrap: "wrap",
              gap: 12,
            }}
          >
            {data.prev_subtopic ? (
              <Link
                href={`/curriculum/${data.prev_subtopic.part_slug}/${data.prev_subtopic.subtopic_slug}`}
                className="btn ghost small"
              >
                ← Prev Subtopic: {data.prev_subtopic.title}
              </Link>
            ) : (
              <span />
            )}
            {data.next_subtopic && (
              <Link
                href={`/curriculum/${data.next_subtopic.part_slug}/${data.next_subtopic.subtopic_slug}`}
                className="btn ghost small"
              >
                Next Subtopic: {data.next_subtopic.title} →
              </Link>
            )}
          </nav>
        )}
      </main>
    </div>
  );
}
