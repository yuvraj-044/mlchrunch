import { HomeClient } from "@/components/HomeClient";
import { serverApiFetch } from "@/lib/server-api";
import type { CurriculumResponse } from "@/lib/types";

export const dynamic = "force-dynamic";

export default async function HomePage() {
  const curriculum = await serverApiFetch<CurriculumResponse>("/api/v1/curriculum");
  return <HomeClient curriculum={curriculum} />;
}
