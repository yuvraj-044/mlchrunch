import re
from typing import Any, Optional
import httpx
from sqlalchemy.orm import Session

from ..config import get_settings
from ..models import GlossaryEntry, LessonRecord, UploadedFile


def _tokenize(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if len(w) > 2}


class AiService:
    """Configurable AI Study Tutor supporting local RAG, Hugging Face, and OpenAI-compatible providers."""

    def __init__(self) -> None:
        self.settings = get_settings()

    def provider_catalog(self) -> list[dict[str, Any]]:
        return [
            {
                "id": "local-rag",
                "name": "Local Curriculum RAG Tutor",
                "configured": True,
                "requires_key": False,
                "default_model": "byteml-tfidf-synthesizer-v1",
                "notes": "Runs locally without external API keys using indexed ByteML lessons, glossary, and workspace file profiles.",
            },
            {
                "id": "huggingface",
                "name": "Hugging Face Inference API",
                "configured": bool(self.settings.hf_token),
                "requires_key": True,
                "default_model": self.settings.hf_model,
                "notes": "Set HF_TOKEN in backend/.env to query open-weights models via router.huggingface.co.",
            },
            {
                "id": "openai-compatible",
                "name": "OpenAI-Compatible Endpoint",
                "configured": bool(self.settings.openai_compat_base_url and self.settings.openai_compat_api_key),
                "requires_key": True,
                "default_model": self.settings.openai_compat_model,
                "notes": "Configure OPENAI_COMPAT_BASE_URL and OPENAI_COMPAT_API_KEY (supports vLLM, Ollama, or hosted APIs).",
            },
        ]

    def answer_question(
        self,
        db: Session,
        question: str,
        mode: str = "explain",
        lesson_slug: Optional[str] = None,
        workspace_id: Optional[str] = None,
        user_id: Optional[str] = None,
        provider_override: Optional[str] = None,
        model_override: Optional[str] = None,
        endpoint_override: Optional[str] = None,
    ) -> dict[str, Any]:
        context = self._gather_context(db, question, lesson_slug, workspace_id, user_id)
        provider = provider_override or self.settings.default_ai_provider or "local-rag"

        if provider == "huggingface" and self.settings.hf_token:
            remote = self._call_huggingface(question, mode, context, model_override or self.settings.hf_model)
            if remote is not None:
                return remote

        if provider == "openai-compatible" and (endpoint_override or self.settings.openai_compat_base_url) and self.settings.openai_compat_api_key:
            remote = self._call_openai_compat(
                question,
                mode,
                context,
                endpoint_override or self.settings.openai_compat_base_url,
                model_override or self.settings.openai_compat_model,
            )
            if remote is not None:
                return remote

        return self._local_rag_synthesize(question, mode, context, requested_provider=provider)

    def _gather_context(
        self,
        db: Session,
        question: str,
        lesson_slug: Optional[str],
        workspace_id: Optional[str],
        user_id: Optional[str],
    ) -> dict[str, Any]:
        q_tokens = _tokenize(question)
        selected_lesson = db.get(LessonRecord, lesson_slug) if lesson_slug else None

        # Rank lessons by keyword overlap
        all_lessons = db.query(LessonRecord).filter(LessonRecord.slug != "welcome").all()
        scored_lessons = []
        for les in all_lessons:
            bag = _tokenize(f"{les.title} {les.summary} {les.part_title}")
            score = len(q_tokens & bag)
            if selected_lesson and les.slug == selected_lesson.slug:
                score += 100
            if score > 0:
                scored_lessons.append((score, les))
        scored_lessons.sort(key=lambda x: x[0], reverse=True)
        top_lessons = [les for _, les in scored_lessons[:3]]
        if selected_lesson and selected_lesson not in top_lessons:
            top_lessons.insert(0, selected_lesson)

        # Rank glossary entries
        terms = db.query(GlossaryEntry).all()
        scored_terms = []
        for g in terms:
            bag = _tokenize(f"{g.term} {g.definition}")
            score = len(q_tokens & bag)
            if score > 0:
                scored_terms.append((score, g))
        scored_terms.sort(key=lambda x: x[0], reverse=True)
        top_terms = [g for _, g in scored_terms[:4]]

        workspace_files: list[dict[str, Any]] = []
        if workspace_id and user_id:
            files = (
                db.query(UploadedFile)
                .filter(UploadedFile.workspace_id == workspace_id, UploadedFile.user_id == user_id)
                .all()
            )
            workspace_files = [{"filename": f.filename, "profile": f.profile_summary} for f in files[:3]]

        return {
            "selected_lesson": selected_lesson,
            "top_lessons": top_lessons,
            "top_terms": top_terms,
            "workspace_files": workspace_files,
        }

    def _local_rag_synthesize(
        self,
        question: str,
        mode: str,
        context: dict[str, Any],
        requested_provider: str,
    ) -> dict[str, Any]:
        top_lessons: list[LessonRecord] = context["top_lessons"]
        top_terms: list[GlossaryEntry] = context["top_terms"]
        files: list[dict[str, Any]] = context["workspace_files"]
        selected: Optional[LessonRecord] = context["selected_lesson"]

        sections: list[str] = []
        citations: list[dict[str, str]] = []

        if selected:
            sections.append(f"### Grounded Context: {selected.title} ({selected.difficulty})")
            sections.append(selected.summary)
            for s in selected.steps[:3]:
                iv_note = f" *(Interview angle: {s['interview']})*" if s.get("interview") else ""
                sections.append(f"- **{s['title']}**: {s['key']}{iv_note}")
            citations.append({"type": "lesson", "slug": selected.slug, "title": selected.title})
        elif top_lessons:
            sections.append("### Relevant Curriculum Lessons")
            for les in top_lessons:
                sections.append(f"- **{les.title}** (`{les.part_title}`): {les.summary}")
                citations.append({"type": "lesson", "slug": les.slug, "title": les.title})

        if top_terms:
            sections.append("\n### Related Glossary Concepts")
            for term in top_terms:
                sections.append(f"- **{term.term}**: {term.definition}")
                citations.append({"type": "glossary", "slug": term.slug, "title": term.term})

        if files:
            sections.append("\n### Workspace File Context")
            for f in files:
                sections.append(f"- `{f['filename']}`: {f['profile']}")

        if mode == "interview_drill":
            topic = selected.title if selected else (top_lessons[0].title if top_lessons else "Machine Learning Systems")
            sections.append(
                f"\n### Interview Mock Drill ({topic})\n"
                f"1. **Clarify & Baseline:** State your assumptions, input/output shapes, and the simplest baseline before proposing {topic}.\n"
                f"2. **Objective & Diagnostics:** Name the training loss, offline ranking/regression metric, and one overfitting/drift failure mode.\n"
                f"3. **Scale Question:** How would your answer to *\"{question}\"* change at 100x dataset size or <50ms serving latency?"
            )
        elif mode == "quiz":
            focus = selected.title if selected else (top_terms[0].term if top_terms else "ML Fundamentals")
            sections.append(
                f"\n### Quick Self-Check Quiz ({focus})\n"
                f"- **Q1:** What core bottleneck does {focus} solve compared to a naive baseline?\n"
                f"- **Q2:** Which loss function or evaluation metric best catches silent failures here?\n"
                f"- **Q3:** Name one production memory, latency, or bias tradeoff."
            )
        else:
            sections.append(
                f"\n### Direct Synthesis for: *\"{question}\"*\n"
                + (
                    f"Connect the mathematical intuition in **{top_lessons[0].title}** with its production constraints: "
                    f"start with clean train/validation splits, verify feature scaling and loss conditioning, and monitor distribution drift post-deployment."
                    if top_lessons
                    else "Break the ML problem into data representation, loss objective, optimization stability, and online serving constraints."
                )
            )

        fallback_note = (
            f" (Note: '{requested_provider}' API key not configured; executed local-rag fallback.)"
            if requested_provider != "local-rag"
            else ""
        )

        return {
            "provider_used": "local-rag",
            "model_used": "byteml-tfidf-synthesizer-v1",
            "answer": "\n".join(sections) + fallback_note,
            "citations": citations,
        }

    def _call_huggingface(self, question: str, mode: str, context: dict[str, Any], model: str) -> Optional[dict[str, Any]]:
        prompt = self._build_system_prompt(question, mode, context)
        url = "https://router.huggingface.co/v1/chat/completions"
        headers = {"Authorization": f"Bearer {self.settings.hf_token}", "Content-Type": "application/json"}
        body = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 550,
            "temperature": 0.3,
        }
        try:
            with httpx.Client(timeout=25.0) as client:
                resp = client.post(url, json=body, headers=headers)
                resp.raise_for_status()
                data = resp.json()
                text = data["choices"][0]["message"]["content"]
                return {
                    "provider_used": "huggingface",
                    "model_used": model,
                    "answer": text,
                    "citations": [{"type": "lesson", "slug": l.slug, "title": l.title} for l in context["top_lessons"]],
                }
        except Exception:
            return None

    def _call_openai_compat(
        self, question: str, mode: str, context: dict[str, Any], base_url: str, model: str
    ) -> Optional[dict[str, Any]]:
        prompt = self._build_system_prompt(question, mode, context)
        url = f"{base_url.rstrip('/')}/chat/completions"
        headers = {"Authorization": f"Bearer {self.settings.openai_compat_api_key}", "Content-Type": "application/json"}
        body = {"model": model, "messages": [{"role": "user", "content": prompt}], "max_tokens": 550, "temperature": 0.3}
        try:
            with httpx.Client(timeout=25.0) as client:
                resp = client.post(url, json=body, headers=headers)
                resp.raise_for_status()
                data = resp.json()
                text = data["choices"][0]["message"]["content"]
                return {
                    "provider_used": "openai-compatible",
                    "model_used": model,
                    "answer": text,
                    "citations": [{"type": "lesson", "slug": l.slug, "title": l.title} for l in context["top_lessons"]],
                }
        except Exception:
            return None

    def _build_system_prompt(self, question: str, mode: str, context: dict[str, Any]) -> str:
        lesson_snips = "\n".join(f"- {l.title}: {l.summary}" for l in context["top_lessons"])
        term_snips = "\n".join(f"- {g.term}: {g.definition}" for g in context["top_terms"])
        return (
            f"You are an expert AI/ML engineering mentor. Mode={mode}.\n"
            f"Relevant lessons:\n{lesson_snips}\n"
            f"Glossary:\n{term_snips}\n"
            f"User question: {question}\n"
            "Respond concisely with intuition, math/code clarity, and an ML interview angle."
        )
