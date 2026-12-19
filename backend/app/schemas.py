from datetime import datetime
from typing import Any, Literal, Optional
from pydantic import BaseModel, Field


class AccountInfo(BaseModel):
    signed_in: bool
    user_id: Optional[str] = None
    email: Optional[str] = None
    display_name: Optional[str] = None
    plan: Literal["free", "pro"] = "free"
    paid: bool = False
    theme: Literal["light", "dark"] = "light"
    preferred_ai_provider: str = "local-rag"
    price_display: str = "$9.99"
    was_price_display: str = "$19.99"
    is_demo: bool = False


class AuthRegisterRequest(BaseModel):
    email: str = Field(min_length=4, max_length=255)
    password: str = Field(min_length=6, max_length=128)
    display_name: str = Field(min_length=1, max_length=120)


class AuthLoginRequest(BaseModel):
    email: str = Field(min_length=4, max_length=255)
    password: str = Field(min_length=1, max_length=128)


class DemoLoginRequest(BaseModel):
    tier: Literal["free", "pro"] = "pro"


class ProfileUpdateRequest(BaseModel):
    display_name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    theme: Optional[Literal["light", "dark"]] = None
    preferred_ai_provider: Optional[str] = Field(default=None, min_length=2, max_length=64)


class ProgressUpdateRequest(BaseModel):
    done: Optional[list[str]] = Field(default=None, max_length=200)
    last_visited_slug: Optional[str] = Field(default=None, max_length=160)
    last_visited_step: Optional[int] = Field(default=None, ge=1, le=50)


class VisitProgressRequest(BaseModel):
    lesson_slug: str = Field(min_length=1, max_length=160)
    step: int = Field(default=1, ge=1, le=50)


class CheckoutCreateResponse(BaseModel):
    session_id: str
    checkout_url: str
    provider: Literal["stripe", "sandbox"]
    amount_cents: int
    currency: str


class SandboxCheckoutConfirmRequest(BaseModel):
    session_id: str = Field(min_length=4, max_length=160)


class WorkspaceCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=140)
    description: str = Field(default="", max_length=1000)


class NoteCreateRequest(BaseModel):
    lesson_slug: str = Field(min_length=1, max_length=160)
    workspace_id: Optional[str] = None
    content: str = Field(min_length=1, max_length=20000)


class NoteUpdateRequest(BaseModel):
    content: str = Field(min_length=1, max_length=20000)


class AiAskRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)
    lesson_slug: Optional[str] = None
    workspace_id: Optional[str] = None
    provider: Optional[str] = None
    mode: Literal["explain", "interview_drill", "quiz"] = "explain"


class JobCreateRequest(BaseModel):
    job_type: Literal["dataset_analysis", "study_guide", "interview_prep"] = "study_guide"
    workspace_id: Optional[str] = None
    file_id: Optional[str] = None
    lesson_slug: Optional[str] = None
    provider: Optional[str] = None
    prompt: str = Field(default="", max_length=2000)


class IntegrationUpdateRequest(BaseModel):
    provider: Literal["local-rag", "huggingface", "openai-compatible"]
    model_name: str = Field(default="", max_length=160)
    endpoint_url: str = Field(default="", max_length=300)
    is_enabled: bool = True


class ExecutionJobOut(BaseModel):
    id: str
    workspace_id: Optional[str]
    job_type: str
    status: str
    provider: str
    input_payload: dict[str, Any]
    output_payload: Optional[dict[str, Any]]
    error_message: Optional[str]
    created_at: datetime
    completed_at: Optional[datetime]


class ExerciseCheckRequest(BaseModel):
    step_index: int = Field(ge=0, le=50)
    selected_index: Optional[int] = Field(default=None, ge=0, le=20)
    text_answer: Optional[str] = Field(default=None, max_length=255)


class ExerciseCheckResponse(BaseModel):
    correct: bool
    expected_index: Optional[int] = None
    explanation: str
    saved: bool = False
    lesson_quiz: Optional[dict[str, int]] = None
