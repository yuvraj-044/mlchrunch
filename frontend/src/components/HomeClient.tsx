"use client";

import React from "react";
import { AppShell } from "./AppShell";
import { WelcomeView } from "./WelcomeView";
import type { CurriculumResponse } from "@/lib/types";

export function HomeClient({ curriculum }: { curriculum: CurriculumResponse }) {
  return (
    <AppShell
      initialAccount={curriculum.account}
      parts={curriculum.parts}
      totalLessons={curriculum.total_lessons}
      activeSlug="welcome"
      welcomeMode
    >
      {({ account }) => (
        <WelcomeView
          parts={curriculum.parts}
          items={curriculum.items}
          totalLessons={curriculum.total_lessons}
          account={account}
          serverProgress={curriculum.progress}
        />
      )}
    </AppShell>
  );
}
