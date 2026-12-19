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

export interface ProgressFraction {
  completed_count: number;
  total_count: number;
  percent: number;
}

export interface QuizStatus {
  attempted: number;
  solved: number;
  total: number;
}

export interface LastVisitedInfo {
  slug: string;
  title: string;
  short_title?: string;
  part_slug?: string;
  part_title?: string;
  chapter_title?: string | null;
  chapter_slug?: string | null;
  step: number;
  total_steps?: number;
  completed?: boolean;
  locked?: boolean;
}

export interface ResumeTargetInfo {
  slug: string;
  title: string;
  part_title: string;
  step: number;
  total_steps: number;
  reason: "last_visited" | "next_uncompleted" | "review_last";
}

export interface LearningProgressState {
  done: string[];
  total_lessons: number;
  completed_count: number;
  overall_percent: number;
  last_visited: LastVisitedInfo | null;
  resume_target: ResumeTargetInfo | null;
  lesson_steps: Record<string, number>;
  topics: Array<{
    part_slug: string;
    part_title: string;
    completed_count: number;
    total_count: number;
    percent: number;
  }>;
  subtopics: Array<{
    part_slug: string;
    subtopic_slug: string;
    title: string;
    completed_count: number;
    total_count: number;
    percent: number;
  }>;
  quiz_summary: {
    attempted_count: number;
    solved_count: number;
    total_exercises: number;
    lesson_quizzes: Record<string, QuizStatus>;
  };
}

export interface CurriculumItem {
  slug: string;
  title: string;
  short_title: string;
  part_slug: string;
  part_title: string;
  part_order: number;
  chapter_title: string | null;
  chapter_slug?: string | null;
  local_order: number;
  global_order: number;
  duration_minutes: number;
  difficulty: "Beginner" | "Intermediate" | "Advanced";
  is_free: boolean;
  is_published: boolean;
  locked: boolean;
  completed?: boolean;
  last_step?: number;
  quiz_status?: QuizStatus;
  summary: string;
  learn_outcomes: string[];
  step_titles: string[];
  step_count: number;
}

export interface CurriculumRefItem {
  slug: string;
  title: string;
  part_slug?: string;
  locked?: boolean;
  label?: string;
}

export interface CurriculumPart {
  part_slug: string;
  part_title: string;
  part_order: number;
  introduction?: string;
  summary?: string;
  subtopics_count?: number;
  learning_objectives?: string[];
  progress?: ProgressFraction;
  lessons: CurriculumItem[];
}

export interface TopicDetail {
  part_slug: string;
  part_title: string;
  introduction: string;
  learning_objectives: string[];
  prerequisites: CurriculumRefItem[];
  subtopics_meta: Array<{
    slug?: string;
    title: string;
    description: string;
    lesson_count?: number;
    completed_count?: number;
    percent?: number;
  }>;
  summary: string;
  practical_applications: string[];
  related_topics: Array<{
    part_slug: string;
    part_title: string;
    summary: string;
  }>;
}

export interface PartNeighborRef {
  part_slug: string;
  part_title: string;
}

export interface PartDetailResponse {
  part_slug: string;
  part_title: string;
  part_order: number;
  progress?: ProgressFraction;
  prev_topic?: PartNeighborRef | null;
  next_topic?: PartNeighborRef | null;
  topic?: TopicDetail;
  lessons: CurriculumItem[];
}

export interface SubtopicNeighborRef {
  part_slug: string;
  part_title: string;
  subtopic_slug: string;
  title: string;
}

export interface SubtopicDetailResponse {
  part_slug: string;
  part_title: string;
  part_order: number;
  progress?: ProgressFraction;
  subtopic: {
    slug: string;
    title: string;
    description: string;
  };
  prev_subtopic: SubtopicNeighborRef | null;
  next_subtopic: SubtopicNeighborRef | null;
  lessons: CurriculumItem[];
}

export interface CurriculumResponse {
  account: AccountInfo;
  total_lessons: number;
  free_lessons: number;
  progress?: LearningProgressState;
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
  lesson_quiz?: QuizStatus | null;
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
  chapter_slug?: string | null;
  duration_minutes: number;
  difficulty: "Beginner" | "Intermediate" | "Advanced";
  is_free: boolean;
  completed?: boolean;
  last_step?: number;
  quiz_status?: QuizStatus;
  sub: string;
  vb: string;
  vbM?: string;
  legend?: Array<[string, string]> | false;
  chips: Array<[string, string]>;
  learn: Array<[string, number]>;
  steps: LessonStep[];
  prerequisites?: CurriculumRefItem[];
  related?: CurriculumRefItem[];
  practical_applications?: string[];
  common_mistakes?: string[];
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
        part_slug?: string;
        part_title: string;
        chapter_title?: string | null;
        chapter_slug?: string | null;
        difficulty: string;
        duration_minutes: number;
        outline: {
          sub: string;
          learn: string[];
          steps: string[];
          links: Array<{ label: string; slug: string; title: string; locked?: boolean }>;
          prerequisites?: CurriculumRefItem[];
          related?: CurriculumRefItem[];
          practical_applications?: string[];
          common_mistakes?: string[];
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
