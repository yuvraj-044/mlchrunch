export interface AccountInfo {
  signed_in: boolean;
  user_id?: string | null;
  email?: string | null;
  display_name?: string | null;
  plan: "free" | "pro";
  paid: boolean;
  theme: "light" | "dark";
  preferred_ai_provider: string;
  price_display: string;
  was_price_display: string;
  is_demo: boolean;
}

export interface CurriculumItem {
  slug: string;
  title: string;
  short_title: string;
  part_slug: string;
  part_title: string;
  part_order: number;
  chapter_title: string | null;
  local_order: number;
  global_order: number;
  duration_minutes: number;
  difficulty: "Beginner" | "Intermediate" | "Advanced";
  is_free: boolean;
  is_published: boolean;
  locked: boolean;
  summary: string;
  learn_outcomes: string[];
  step_titles: string[];
  step_count: number;
}

export interface CurriculumPart {
  part_slug: string;
  part_title: string;
  part_order: number;
  lessons: CurriculumItem[];
}

export interface CurriculumResponse {
  account: AccountInfo;
  total_lessons: number;
  free_lessons: number;
  parts: CurriculumPart[];
  items: CurriculumItem[];
}

export interface LessonCodeBlock {
  language: string;
  title: string;
  snippet: string;
}

export interface LessonExercise {
  kind: "mcq" | "text";
  prompt: string;
  options: string[];
  hint?: string;
}

export interface ExerciseCheckResponse {
  correct: boolean;
  expected_index: number | null;
  explanation: string;
  saved: boolean;
}

export interface ExerciseAttemptEntry {
  selected_answer: string;
  is_correct: boolean;
}

export interface LessonStep {
  name: string;
  tag: string;
  title: string;
  body: string[];
  key: string;
  interview?: string;
  code?: LessonCodeBlock;
  exercise?: LessonExercise;
  svg: string;
  svgM?: string;
  stats?: Record<string, string>;
  hide?: string[];
}

export interface LessonPayload {
  slug: string;
  title: string;
  part_slug: string;
  part_title: string;
  chapter_title: string | null;
  duration_minutes: number;
  difficulty: "Beginner" | "Intermediate" | "Advanced";
  is_free: boolean;
  sub: string;
  vb: string;
  vbM?: string;
  legend?: Array<[string, string]> | false;
  chips: Array<[string, string]>;
  learn: Array<[string, number]>;
  steps: LessonStep[];
}

export interface LessonGlossaryItem {
  m: string;
  t: string;
  d: string;
  slug: string;
}

export interface LessonNeighbor {
  slug: string;
  title: string;
  locked: boolean;
}

export interface LessonResponse {
  account: AccountInfo;
  state:
    | { kind: "welcome" }
    | { kind: "soon"; title: string }
    | {
        kind: "locked";
        slug: string;
        title: string;
        part_title: string;
        difficulty: string;
        duration_minutes: number;
        outline: {
          sub: string;
          learn: string[];
          steps: string[];
          links: Array<{ label: string; slug: string; title: string }>;
        };
      }
    | {
        kind: "ok";
        lesson: LessonPayload;
        glossary: LessonGlossaryItem[];
        next: LessonNeighbor | null;
        prev: LessonNeighbor | null;
      };
  next: LessonNeighbor | null;
  prev: LessonNeighbor | null;
}

export interface GlossaryTerm {
  slug: string;
  term: string;
  letter_group: string;
  definition: string;
  related_lesson_slug: string | null;
}

export interface Workspace {
  id: string;
  name: string;
  description: string;
  created_at: string;
  file_count: number;
  note_count: number;
}

export interface UploadedFileItem {
  id: string;
  workspace_id: string;
  filename: string;
  content_type: string;
  size_bytes: number;
  profile_summary: Record<string, unknown> | null;
  created_at: string;
}

export interface LessonNoteItem {
  id: string;
  lesson_slug: string;
  workspace_id: string | null;
  content: string;
  created_at: string;
  updated_at: string;
}

export interface ExecutionJobItem {
  id: string;
  workspace_id: string | null;
  job_type: string;
  status: string;
  provider: string;
  input_payload: Record<string, unknown>;
  output_payload: Record<string, unknown> | null;
  error_message: string | null;
  created_at: string;
  completed_at: string | null;
}
