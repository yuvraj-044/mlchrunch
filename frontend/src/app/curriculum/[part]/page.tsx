import Link from "next/link";
import { notFound } from "next/navigation";
import { SimpleHeader } from "@/components/SimpleHeader";
import { serverApiFetch } from "@/lib/server-api";

export const dynamic = "force-dynamic";

interface PartDetailResponse {
  part_slug: string;
  part_title: string;
  part_order: number;
  lessons: Array<{
    slug: string;
    title: string;
    chapter_title: string | null;
    duration_minutes: number;
    difficulty: string;
    is_free: boolean;
    locked: boolean;
    summary: string;
    learn_outcomes: string[];
    step_titles: string[];
  }>;
}

export default async function CurriculumPartPage({ params }: { params: Promise<{ part: string }> }) {
  const { part } = await params;
  const data = await serverApiFetch<PartDetailResponse>(`/api/v1/curriculum/${encodeURIComponent(part)}`).catch(() => null);
  if (!data) notFound();

  const chapters: Array<{ name: string | null; lessons: typeof data.lessons }> = [];
  for (const les of data.lessons) {
    const last = chapters[chapters.length - 1];
    if (!last || last.name !== les.chapter_title) chapters.push({ name: les.chapter_title, lessons: [les] });
    else last.lessons.push(les);
  }

  return (
    <div style={{ minHeight: "100dvh", display: "flex", flexDirection: "column" }}>
      <SimpleHeader />
      <main style={{ maxWidth: 900, width: "100%", margin: "0 auto", padding: "32px 20px 64px" }}>
        <div style={{ fontSize: 12, color: "var(--mut)", marginBottom: 8 }}>
          <Link href="/curriculum" style={{ color: "var(--acc)", textDecoration: "underline" }}>Curriculum</Link> / {data.part_title}
        </div>
        <h1 style={{ margin: "0 0 8px", fontSize: 28, fontWeight: 800 }}>{data.part_title}</h1>
        <p style={{ margin: "0 0 24px", fontSize: 13, color: "var(--mut)" }}>
          {data.lessons.length} short animated lessons with a takeaway and an interview angle in every one.
        </p>

        {chapters.map((ch) => (
          <section key={ch.name ?? "root"} style={{ marginBottom: 28 }}>
            {ch.name && <h2 style={{ fontSize: 17, fontWeight: 800, marginBottom: 14 }}>{ch.name}</h2>}
            <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
              {ch.lessons.map((l) => (
                <article key={l.slug} style={{ borderBottom: "1px dashed var(--line)", paddingBottom: 16 }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
                    <Link href={`/learn/${l.slug}`} style={{ fontSize: 16, fontWeight: 800, color: "var(--acc)" }}>
                      {l.title}
                    </Link>
                    {l.is_free && <span className="pill g">Free</span>}
                    <span className="pill">{l.duration_minutes} min</span>
                    <span className="pill">{l.difficulty}</span>
                  </div>
                  <p style={{ margin: "6px 0 8px", fontSize: 12, color: "var(--mut)" }}>{l.summary}</p>
                  <ul style={{ margin: "0 0 8px", paddingLeft: 18, fontSize: 12 }}>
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
        ))}
      </main>
    </div>
  );
}
