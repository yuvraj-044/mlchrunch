-- ByteML Supabase PostgreSQL Schema & Row-Level Security Migration
-- Run against Supabase Postgres when deploying to production.

create extension if not exists "pgcrypto";

create table if not exists public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  email text not null unique,
  display_name text not null,
  theme text not null default 'light' check (theme in ('light', 'dark')),
  preferred_ai_provider text not null default 'local-rag',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.entitlements (
  user_id uuid primary key references auth.users(id) on delete cascade,
  plan text not null default 'free' check (plan in ('free', 'pro')),
  paid boolean not null default false,
  stripe_customer_id text,
  stripe_session_id text unique,
  amount_cents integer,
  currency text default 'usd',
  purchased_at timestamptz,
  updated_at timestamptz not null default now()
);

create table if not exists public.payment_orders (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  provider text not null default 'stripe',
  external_session_id text unique not null,
  status text not null default 'pending' check (status in ('pending', 'paid', 'failed', 'cancelled')),
  amount_cents integer not null,
  currency text not null default 'usd',
  created_at timestamptz not null default now(),
  completed_at timestamptz
);

create table if not exists public.user_progress (
  user_id uuid primary key references auth.users(id) on delete cascade,
  completed_slugs jsonb not null default '[]'::jsonb,
  last_visited_slug text,
  last_visited_step integer not null default 1,
  lesson_steps jsonb not null default '{}'::jsonb,
  updated_at timestamptz not null default now()
);

create table if not exists public.workspaces (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  name text not null,
  description text not null default '',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.uploaded_files (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references public.workspaces(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  filename text not null,
  content_type text not null,
  size_bytes integer not null,
  storage_path text not null,
  profile_summary jsonb,
  created_at timestamptz not null default now()
);

create table if not exists public.lesson_notes (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  workspace_id uuid references public.workspaces(id) on delete set null,
  lesson_slug text not null,
  content text not null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.execution_jobs (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  workspace_id uuid references public.workspaces(id) on delete set null,
  job_type text not null,
  status text not null default 'queued' check (status in ('queued', 'running', 'completed', 'failed')),
  provider text not null default 'local-rag',
  input_payload jsonb not null default '{}'::jsonb,
  output_payload jsonb,
  error_message text,
  created_at timestamptz not null default now(),
  completed_at timestamptz
);

create table if not exists public.integration_configs (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  provider text not null,
  model_name text not null default '',
  endpoint_url text not null default '',
  is_enabled boolean not null default true,
  updated_at timestamptz not null default now(),
  unique (user_id, provider)
);

-- Enable Row-Level Security on all user tables
alter table public.profiles enable row level security;
alter table public.entitlements enable row level security;
alter table public.payment_orders enable row level security;
alter table public.user_progress enable row level security;
alter table public.workspaces enable row level security;
alter table public.uploaded_files enable row level security;
alter table public.lesson_notes enable row level security;
alter table public.execution_jobs enable row level security;
alter table public.integration_configs enable row level security;

create policy "Users manage own profile" on public.profiles for all using (auth.uid() = id);
create policy "Users read own entitlement" on public.entitlements for select using (auth.uid() = user_id);
create policy "Users read own orders" on public.payment_orders for select using (auth.uid() = user_id);
create policy "Users manage own progress" on public.user_progress for all using (auth.uid() = user_id);
create policy "Users manage own workspaces" on public.workspaces for all using (auth.uid() = user_id);
create policy "Users manage own files" on public.uploaded_files for all using (auth.uid() = user_id);
create policy "Users manage own notes" on public.lesson_notes for all using (auth.uid() = user_id);
create policy "Users manage own jobs" on public.execution_jobs for all using (auth.uid() = user_id);
create policy "Users manage own integrations" on public.integration_configs for all using (auth.uid() = user_id);

create table if not exists public.exercise_attempts (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  lesson_slug text not null,
  step_index integer not null,
  selected_answer text not null,
  is_correct boolean not null default false,
  created_at timestamptz not null default now()
);

alter table public.exercise_attempts enable row level security;
create policy "Users manage own exercise attempts" on public.exercise_attempts for all using (auth.uid() = user_id);

-- Structured Topics & Curriculum Extensions
create table if not exists public.topics (
  part_slug text primary key,
  part_title text not null,
  part_order integer not null,
  introduction text not null default '',
  learning_objectives jsonb not null default '[]'::jsonb,
  prerequisite_slugs jsonb not null default '[]'::jsonb,
  subtopics_meta jsonb not null default '[]'::jsonb,
  related_topic_slugs jsonb not null default '[]'::jsonb,
  summary text not null default '',
  practical_applications jsonb not null default '[]'::jsonb
);

create table if not exists public.lessons (
  slug text primary key,
  title text not null unique,
  short_title text not null,
  part_slug text not null,
  part_title text not null,
  part_order integer not null,
  chapter_title text,
  local_order integer not null,
  global_order integer not null,
  duration_minutes integer not null default 4,
  difficulty text not null default 'Beginner',
  is_free boolean not null default false,
  is_published boolean not null default true,
  summary text not null,
  view_box text not null default '0 0 920 460',
  mobile_view_box text not null default '0 0 400 472',
  legend jsonb,
  chips jsonb not null default '[]'::jsonb,
  learn_checkpoints jsonb not null default '[]'::jsonb,
  steps jsonb not null default '[]'::jsonb,
  glossary_terms jsonb not null default '[]'::jsonb,
  prerequisite_slugs jsonb not null default '[]'::jsonb,
  related_slugs jsonb not null default '[]'::jsonb,
  practical_applications jsonb not null default '[]'::jsonb,
  common_mistakes jsonb not null default '[]'::jsonb
);
