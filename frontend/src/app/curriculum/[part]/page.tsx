import Link from "next/link";
import { notFound } from "next/navigation";
import { SimpleHeader } from "@/components/SimpleHeader";
import { serverApiFetch } from "@/lib/server-api";
import type { PartDetailResponse } from "@/lib/types";

export const dynamic = "force-dynamic";

export default async function CurriculumPartPage({ params }: { params: Promise<{ part: string }> }) {
  const { part } = await params;
  const data = await serverApiFetch<PartDetailResponse>(`/api/v1/curriculum/${encodeURIComponent(part)}`).catch(() => null);
  if (!data) notFound();

  const topic = data.topic;
  const visibleLessons = data.lessons.filter((l) => l.slug !== "welcome");

  const chapters: Array<{ name: string | null; slug: string | null; lessons: typeof visibleLessons }> = [];
  for (const les of visibleLessons) {
    const last = chapters[chapters.length - 1];
    if (!last || last.name !== les.chapter_title) chapters.push({ name: les.chapter_title, slug: les.chapter_slug ?? null, lessons: [les] });
    else last.lessons.push(les);
  }

  const subtopicDescMap = new Map((topic?.subtopics_meta ?? []).map((s) => [s.title, s.description]));
  const subtopicProgMap = new Map((topic?.subtopics_meta ?? []).map((s) => [s.title, s]));
  const topicProg = data.progress ?? {
    completed_count: visibleLessons.filter((l) => l.completed).length,
    total_count: visibleLessons.length,
    percent: visibleLessons.length > 0 ? Math.round((visibleLessons.filter((l) => l.completed).length / visibleLessons.length) * 100) : 0,
  };

  return (
    <div style={{ minHeight: "100dvh", display: "flex", flexDirection: "column" }}>
      <SimpleHeader />
      <main style={{ maxWidth: 920, width: "100%", margin: "0 auto", padding: "32px 20px 64px" }}>
        <div style={{ fontSize: 12, color: "var(--mut)", marginBottom: 8 }}>
          <Link href="/curriculum" style={{ color: "var(--acc)", textDecoration: "underline" }}>
            Curriculum
          </Link>{" "}
          / {data.part_title}
        </div>
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: 10, marginBottom: 10 }}>
          <h1 style={{ margin: 0, fontSize: 28, fontWeight: 800 }}>{data.part_title}</h1>
          <span className={`pill ${topicProg.completed_count === topicProg.total_count && topicProg.total_count > 0 ? "g" : ""}`}>
            Topic Progress: {topicProg.completed_count}/{topicProg.total_count} ({topicProg.percent}%)
          </span>
        </div>
        {topic?.introduction ? (
          <p style={{ margin: "0 0 18px", fontSize: 14, color: "var(--ink)", lineHeight: 1.65 }}>
            {topic.introduction}
          </p>
        ) : (
          <p style={{ margin: "0 0 18px", fontSize: 13, color: "var(--mut)" }}>
            {visibleLessons.length} structured lessons covering intuitive foundations, worked math, code, and ML interview perspective.
          </p>
        )}

        {(topic?.prerequisites?.length || topic?.learning_objectives?.length) && (
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(auto-fit, minmax(260px, 1fr))",
              gap: 14,
              marginBottom: 24,
            }}
          >
            {topic.learning_objectives && topic.learning_objectives.length > 0 && (
              <section
                style={{
                  background: "var(--panel)",
                  border: "1px solid var(--line)",
                  borderRadius: 12,
                  padding: "14px 16px",
                }}
              >
                <h2 style={{ margin: "0 0 8px", fontSize: 12, fontWeight: 800, textTransform: "uppercase", letterSpacing: "0.06em" }}>
                  Learning Objectives
                </h2>
                <ul style={{ margin: 0, paddingLeft: 18, fontSize: 12.5, lineHeight: 1.55 }}>
                  {topic.learning_objectives.map((obj, idx) => (
                    <li key={idx} style={{ marginBottom: 4 }}>{obj}</li>
                  ))}
                </ul>
              </section>
            )}

            <section
              style={{
                background: "var(--panel)",
                border: "1px solid var(--line)",
                borderRadius: 12,
                padding: "14px 16px",
              }}
            >
              <h2 style={{ margin: "0 0 8px", fontSize: 12, fontWeight: 800, textTransform: "uppercase", letterSpacing: "0.06em" }}>
                Prerequisites & Scope
              </h2>
              <div style={{ fontSize: 12, color: "var(--mut)", marginBottom: 10 }}>
                {visibleLessons.length} lessons · {visibleLessons.filter((l) => l.is_free).length} free
                {topic?.subtopics_meta?.length ? ` · ${topic.subtopics_meta.length} subtopics` : ""}
              </div>
              {topic?.prerequisites && topic.prerequisites.length > 0 ? (
                <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
                  {topic.prerequisites.map((pr) => (
                    <Link key={pr.slug} href={`/learn/${pr.slug}`} className="pill">
                      {pr.title}
                    </Link>
                  ))}
                </div>
              ) : (
                <div style={{ fontSize: 12, color: "var(--mut)" }}>No prior lessons required — start right here.</div>
              )}
            </section>
          </div>
        )}

        {chapters.map((ch) => {
          const subDesc = ch.name ? subtopicDescMap.get(ch.name) : undefined;
          const subProg = ch.name ? subtopicProgMap.get(ch.name) : undefined;
          return (
            <section key={ch.name ?? "root"} style={{ marginBottom: 30 }}>
              {ch.name && (
                <div style={{ marginBottom: 14 }}>
                  <div style={{ display: "flex", alignItems: "baseline", justifyContent: "space-between", gap: 12, flexWrap: "wrap", marginBottom: 4 }}>
                    <h2 style={{ fontSize: 18, fontWeight: 800, margin: 0 }}>
                      {ch.slug ? (
                        <Link href={`/curriculum/${data.part_slug}/${ch.slug}`} style={{ color: "var(--ink)" }}>
                          {ch.name}
                        </Link>
                      ) : (
                        ch.name
                      )}
                    </h2>
                    <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                      {subProg && typeof subProg.completed_count === "number" && (
                        <span className="pill">
                          {subProg.completed_count}/{subProg.lesson_count ?? ch.lessons.length} ({subProg.percent ?? 0}%)
                        </span>
                      )}
                      {ch.slug && (
                        <Link href={`/curriculum/${data.part_slug}/${ch.slug}`} style={{ fontSize: 12, color: "var(--acc)" }}>
                          Open subtopic →
                        </Link>
                      )}
                    </div>
                  </div>
                  {subDesc && <p style={{ margin: 0, fontSize: 12.5, color: "var(--mut)", lineHeight: 1.5 }}>{subDesc}</p>}
                </div>
              )}
              <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
                {ch.lessons.map((l) => (
                  <article key={l.slug} style={{ borderBottom: "1px dashed var(--line)", paddingBottom: 16 }}>
                    <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
                      <Link href={`/learn/${l.slug}`} style={{ fontSize: 16, fontWeight: 800, color: "var(--acc)" }}>
                        {l.title}
                      </Link>
                      {l.is_free && <span className="pill g">Free</span>}
                      {l.completed && <span className="pill g">✓ Done</span>}
                      {l.quiz_status && l.quiz_status.solved > 0 && (
                        <span className="pill">Quiz {l.quiz_status.solved}/{l.quiz_status.total}</span>
                      )}
                      {l.last_step && l.last_step > 1 && !l.completed && (
                        <span className="pill">Step {l.last_step}</span>
                      )}
                      <span className="pill">{l.duration_minutes} min</span>
                      <span className="pill">{l.difficulty}</span>
                    </div>
                    <p style={{ margin: "6px 0 8px", fontSize: 12.5, color: "var(--mut)", lineHeight: 1.5 }}>{l.summary}</p>
                    <ul style={{ margin: "0 0 8px", paddingLeft: 18, fontSize: 12, lineHeight: 1.5 }}>
                      {l.learn_outcomes.map((o, idx) => (
                        <li key={idx}>{o}</li>
                      ))}
                    </ul>
                    <div style={{ fontSize: 11, color: "var(--mut)" }}>
                      {l.step_titles.length} steps: {l.step_titles.join(" · ")}
                    </div>
                  </article>
                ))}
              </div>
            </section>
          );
        })}

        {topic && (topic.practical_applications.length > 0 || topic.summary || topic.related_topics.length > 0) && (
          <section
            style={{
              marginTop: 24,
              background: "var(--panel)",
              border: "1px solid var(--line)",
              borderRadius: 12,
              padding: "16px 18px",
              display: "flex",
              flexDirection: "column",
              gap: 14,
            }}
          >
            {topic.practical_applications.length > 0 && (
              <div>
                <h2 style={{ margin: "0 0 6px", fontSize: 12, fontWeight: 800, textTransform: "uppercase", letterSpacing: "0.06em" }}>
                  Practical Applications
                </h2>
                <ul style={{ margin: 0, paddingLeft: 18, fontSize: 12.5, lineHeight: 1.55 }}>
                  {topic.practical_applications.map((app, idx) => (
                    <li key={idx}>{app}</li>
                  ))}
                </ul>
              </div>
            )}

            {topic.summary && (
              <div>
                <h2 style={{ margin: "0 0 6px", fontSize: 12, fontWeight: 800, textTransform: "uppercase", letterSpacing: "0.06em" }}>
                  Topic Summary
                </h2>
                <p style={{ margin: 0, fontSize: 12.5, color: "var(--mut)", lineHeight: 1.6 }}>{topic.summary}</p>
              </div>
            )}

            {topic.related_topics.length > 0 && (
              <div>
                <h2 style={{ margin: "0 0 8px", fontSize: 12, fontWeight: 800, textTransform: "uppercase", letterSpacing: "0.06em" }}>
                  Related Topics
                </h2>
                <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))", gap: 10 }}>
                  {topic.related_topics.map((rt) => (
                    <Link
                      key={rt.part_slug}
                      href={`/curriculum/${rt.part_slug}`}
                      style={{
                        display: "block",
                        padding: "10px 12px",
                        borderRadius: 10,
                        border: "1px solid var(--line)",
                        background: "var(--panel2)",
                      }}
                    >
                      <div style={{ fontSize: 13, fontWeight: 700, color: "var(--acc)", marginBottom: 4 }}>{rt.part_title}</div>
                      {rt.summary && <div style={{ fontSize: 11.5, color: "var(--mut)", lineHeight: 1.4 }}>{rt.summary}</div>}
                    </Link>
                  ))}
                </div>
              </div>
            )}
          </section>
        )}

        {(data.prev_topic || data.next_topic) && (
          <nav
            aria-label="Topic navigation"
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
            {data.prev_topic ? (
              <Link href={`/curriculum/${data.prev_topic.part_slug}`} className="btn ghost small">
                ← {data.prev_topic.part_title}
              </Link>
            ) : (
              <span />
            )}
            {data.next_topic && (
              <Link href={`/curriculum/${data.next_topic.part_slug}`} className="btn ghost small">
                {data.next_topic.part_title} →
              </Link>
            )}
          </nav>
        )}
      </main>
    </div>
  );
}
