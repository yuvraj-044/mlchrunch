import { notFound } from "next/navigation";
import { LessonClient } from "@/components/LessonClient";
import { serverApiFetch } from "@/lib/server-api";
import type { CurriculumResponse, LessonResponse } from "@/lib/types";

export const dynamic = "force-dynamic";

export default async function LessonPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const [curriculum, lessonData] = await Promise.all([
    serverApiFetch<CurriculumResponse>("/api/v1/curriculum"),
    serverApiFetch<LessonResponse>(`/api/v1/lessons/${encodeURIComponent(slug)}`).catch(() => null),
  ]);

  if (!lessonData) notFound();

  return <LessonClient slug={slug} curriculum={curriculum} lessonData={lessonData} />;
}
