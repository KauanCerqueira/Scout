from __future__ import annotations

from datetime import UTC, date, datetime
from enum import StrEnum
from typing import Any
from uuid import uuid4

from sqlalchemy import Column, JSON, String, Text, UniqueConstraint
from sqlmodel import Field, SQLModel


def utc_now() -> datetime:
    return datetime.now(UTC)


def new_id() -> str:
    return str(uuid4())


class ProfileStatus(StrEnum):
    DRAFT = "rascunho"
    ACTIVE = "ativo"


class ApplicationMode(StrEnum):
    MANUAL = "manual"
    AUTOMATIC = "automatico"


class ManualReviewReason(StrEnum):
    GAP_FABRICATION = "gap_fabricacao"
    LOW_SCORE_RELEVANT = "score_baixo_mas_relevante"
    DAILY_LIMIT_REACHED = "teto_diario_atingido"
    PLATFORM_DISABLED = "plataforma_desabilitada"
    ACCOUNT_NOT_CONFIGURED = "conta_nao_configurada"
    CAPTCHA_REPEATED = "captcha_repetido"
    SUBMISSION_UNKNOWN = "submissao_status_desconhecido"
    SOURCE_INACTIVE = "fonte_inativa"
    KILL_SWITCH_ACTIVE = "kill_switch_ativo"
    PROFILE_MANUAL = "perfil_manual"
    SUBMISSION_FAILED = "submissao_falhou"


class ManualReviewStatus(StrEnum):
    PENDING = "pendente"
    APPROVED = "aprovado"
    REJECTED = "rejeitado"


class OnboardingStage(StrEnum):
    UPLOAD = "upload"
    QUESTIONS = "perguntas"
    SALARY = "salario"
    READY = "pronto"
    CONFIRMED = "confirmado"
    FAILED = "falhou"


class ApplicationStatus(StrEnum):
    READY = "pronta"
    RESERVED = "reservada"
    SUBMITTING = "em_envio"
    WAITING_HUMAN = "aguardando_humano"
    SUBMITTED = "enviada"
    MANUAL_REVIEW = "revisao_manual"
    UNKNOWN = "falha_ambigua"
    FAILED = "falha_final"
    CANCELLED = "cancelada"


class DiscoveryRunStatus(StrEnum):
    QUEUED = "na_fila"
    RUNNING = "buscando"
    COMPLETED = "concluida"
    PARTIAL = "parcial"
    FAILED = "falhou"


class UserStatus(StrEnum):
    ACTIVE = "ativo"
    LEGACY_UNCLAIMED = "legacy_unclaimed"
    DISABLED = "desativado"


class SubscriptionStatus(StrEnum):
    TRIAL = "trial"
    ACTIVE = "ativa"
    PAST_DUE = "inadimplente"
    CANCELED = "cancelada"


class User(SQLModel, table=True):
    __tablename__ = "users"

    id: str = Field(default_factory=new_id, primary_key=True)
    name: str = Field(min_length=1, max_length=120)
    email: str = Field(unique=True, index=True, min_length=3, max_length=320)
    password_hash: str | None = Field(default=None, max_length=512)
    status: UserStatus = Field(default=UserStatus.ACTIVE, sa_column=Column(String(30), nullable=False, index=True))
    email_verified_at: datetime | None = Field(default=None)
    created_at: datetime = Field(default_factory=utc_now, nullable=False)
    updated_at: datetime = Field(default_factory=utc_now, nullable=False)
    deleted_at: datetime | None = Field(default=None)


class UserSession(SQLModel, table=True):
    __tablename__ = "user_sessions"

    id: str = Field(default_factory=new_id, primary_key=True)
    user_id: str = Field(foreign_key="users.id", index=True)
    token_hash: str = Field(unique=True, index=True, min_length=64, max_length=64)
    expires_at: datetime = Field(index=True)
    created_at: datetime = Field(default_factory=utc_now, nullable=False)
    revoked_at: datetime | None = Field(default=None)


class Subscription(SQLModel, table=True):
    __tablename__ = "subscriptions"

    id: str = Field(default_factory=new_id, primary_key=True)
    user_id: str = Field(foreign_key="users.id", unique=True, index=True)
    provider: str = Field(default="local", max_length=40)
    provider_customer_id: str | None = Field(default=None, max_length=200)
    provider_subscription_id: str | None = Field(default=None, max_length=200)
    plan_code: str = Field(default="scout_individual", max_length=80)
    status: SubscriptionStatus = Field(default=SubscriptionStatus.TRIAL, sa_column=Column(String(30), nullable=False, index=True))
    trial_opportunity_limit: int = Field(default=3, ge=0)
    current_period_end: datetime | None = Field(default=None)
    cancel_at_period_end: bool = Field(default=False)
    created_at: datetime = Field(default_factory=utc_now, nullable=False)
    updated_at: datetime = Field(default_factory=utc_now, nullable=False)


class UsageEvent(SQLModel, table=True):
    __tablename__ = "usage_events"

    id: str = Field(default_factory=new_id, primary_key=True)
    user_id: str = Field(foreign_key="users.id", index=True)
    profile_id: str | None = Field(default=None, foreign_key="profiles.id", index=True)
    metric: str = Field(index=True, min_length=1, max_length=80)
    quantity: int = Field(default=1, ge=1)
    idempotency_key: str = Field(unique=True, min_length=1, max_length=200)
    cost_usd_micros: int = Field(default=0, ge=0)
    occurred_at: datetime = Field(default_factory=utc_now, nullable=False, index=True)


class Profile(SQLModel, table=True):
    __tablename__ = "profiles"
    __table_args__ = (UniqueConstraint("user_id"),)

    id: str = Field(default_factory=new_id, primary_key=True)
    user_id: str | None = Field(default=None, foreign_key="users.id", index=True)
    status: ProfileStatus = Field(default=ProfileStatus.DRAFT, sa_column=Column(String(20), nullable=False, index=True))
    current_version_id: str | None = Field(default=None, index=True)
    created_at: datetime = Field(default_factory=utc_now, nullable=False)
    updated_at: datetime = Field(default_factory=utc_now, nullable=False)


class ProfileVersion(SQLModel, table=True):
    __tablename__ = "profile_versions"
    __table_args__ = (UniqueConstraint("profile_id", "number"),)

    id: str = Field(default_factory=new_id, primary_key=True)
    profile_id: str = Field(foreign_key="profiles.id", index=True)
    number: int = Field(ge=1)
    label: str = Field(min_length=1, max_length=120)
    profession: str = Field(min_length=1, max_length=120)
    target_roles: list[str] = Field(default_factory=list, sa_column=Column(JSON, nullable=False))
    locations: list[str] = Field(default_factory=list, sa_column=Column(JSON, nullable=False))
    work_models: list[str] = Field(default_factory=list, sa_column=Column(JSON, nullable=False))
    known_gaps: list[str] = Field(default_factory=list, sa_column=Column(JSON, nullable=False))
    salary_min_brl: int | None = Field(default=None, ge=0)
    salary_max_brl: int | None = Field(default=None, ge=0)
    attributes: dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    confirmed_at: datetime | None = Field(default=None)
    created_at: datetime = Field(default_factory=utc_now, nullable=False)


class ProfileSettings(SQLModel, table=True):
    __tablename__ = "profile_settings"

    profile_id: str = Field(foreign_key="profiles.id", primary_key=True)
    application_mode: ApplicationMode = Field(default=ApplicationMode.MANUAL, sa_column=Column(String(20), nullable=False))
    score_threshold: int = Field(default=70, ge=0, le=100)
    daily_submission_limit: int = Field(default=10, ge=0)
    kill_switch_enabled: bool = Field(default=False)
    updated_at: datetime = Field(default_factory=utc_now, nullable=False)


class ProfilePlatformConfig(SQLModel, table=True):
    __tablename__ = "profile_platform_configs"
    __table_args__ = (UniqueConstraint("profile_id", "platform"),)

    id: str = Field(default_factory=new_id, primary_key=True)
    profile_id: str = Field(foreign_key="profiles.id", index=True)
    platform: str = Field(index=True, min_length=1, max_length=40)
    discovery_enabled: bool = Field(default=True)
    submission_enabled: bool = Field(default=False)
    account_configured: bool = Field(default=False)
    automation_blocked_at: datetime | None = Field(default=None)
    automation_block_reason: str | None = Field(default=None, max_length=100)


class SourceHealth(SQLModel, table=True):
    __tablename__ = "source_health"

    platform: str = Field(primary_key=True, max_length=40)
    active: bool = Field(default=True)
    disabled_reason: str | None = Field(default=None, max_length=200)
    consecutive_failures: int = Field(default=0, ge=0)
    last_success_at: datetime | None = Field(default=None)
    updated_at: datetime = Field(default_factory=utc_now, nullable=False)


class DiscoveryRun(SQLModel, table=True):
    __tablename__ = "discovery_runs"

    id: str = Field(default_factory=new_id, primary_key=True)
    profile_id: str = Field(foreign_key="profiles.id", index=True)
    status: DiscoveryRunStatus = Field(
        default=DiscoveryRunStatus.QUEUED,
        sa_column=Column(String(20), nullable=False, index=True),
    )
    platforms: list[str] = Field(default_factory=list, sa_column=Column(JSON, nullable=False))
    completed_platforms: list[str] = Field(default_factory=list, sa_column=Column(JSON, nullable=False))
    failed_platforms: dict[str, str] = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    evaluation_ids: list[str] = Field(default_factory=list, sa_column=Column(JSON, nullable=False))
    started_at: datetime | None = Field(default=None)
    finished_at: datetime | None = Field(default=None)
    created_at: datetime = Field(default_factory=utc_now, nullable=False, index=True)


class AuthenticationChallenge(SQLModel, table=True):
    __tablename__ = "authentication_challenges"
    __table_args__ = (UniqueConstraint("profile_id", "platform", "local_date", "ordinal"),)

    id: str = Field(default_factory=new_id, primary_key=True)
    profile_id: str = Field(foreign_key="profiles.id", index=True)
    platform: str = Field(index=True, min_length=1, max_length=40)
    local_date: date = Field(index=True)
    ordinal: int = Field(ge=1)
    challenge_type: str = Field(max_length=40)
    created_at: datetime = Field(default_factory=utc_now, nullable=False)


class Job(SQLModel, table=True):
    __tablename__ = "jobs"
    __table_args__ = (UniqueConstraint("source", "url"),)

    id: str = Field(default_factory=new_id, primary_key=True)
    source: str = Field(index=True, min_length=1, max_length=40)
    url: str = Field(min_length=1, max_length=2048)
    title: str = Field(min_length=1, max_length=300)
    company: str | None = Field(default=None, max_length=200)
    location: str | None = Field(default=None, max_length=160)
    work_model: str | None = Field(default=None, max_length=40)
    description: str | None = Field(default=None, sa_column=Column(Text, nullable=True))
    content_hash: str | None = Field(default=None, max_length=64)
    salary_currency: str = Field(default="BRL", max_length=3)
    salary_min_brl: int | None = Field(default=None, ge=0)
    salary_max_brl: int | None = Field(default=None, ge=0)
    created_at: datetime = Field(default_factory=utc_now, nullable=False)


class OnboardingSession(SQLModel, table=True):
    __tablename__ = "onboarding_sessions"

    id: str = Field(default_factory=new_id, primary_key=True)
    profile_id: str = Field(foreign_key="profiles.id", index=True)
    stage: OnboardingStage = Field(default=OnboardingStage.UPLOAD, sa_column=Column(String(20), nullable=False, index=True))
    external_processing_notice_at: datetime | None = Field(default=None)
    extracted_proposal: dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    questions: list[dict[str, Any]] = Field(default_factory=list, sa_column=Column(JSON, nullable=False))
    answers: dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    salary_research: dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    last_error: str | None = Field(default=None, max_length=300)
    created_at: datetime = Field(default_factory=utc_now, nullable=False)
    updated_at: datetime = Field(default_factory=utc_now, nullable=False)


class ResumeUpload(SQLModel, table=True):
    __tablename__ = "resume_uploads"

    id: str = Field(default_factory=new_id, primary_key=True)
    session_id: str = Field(foreign_key="onboarding_sessions.id", index=True)
    sha256: str = Field(min_length=64, max_length=64)
    media_type: str = Field(max_length=100)
    byte_size: int = Field(ge=1)
    extracted_characters: int = Field(default=0, ge=0)
    created_at: datetime = Field(default_factory=utc_now, nullable=False)


class Evaluation(SQLModel, table=True):
    __tablename__ = "evaluations"
    __table_args__ = (
        UniqueConstraint(
            "profile_id",
            "profile_version_id",
            "job_id",
            "scorer_version",
            "job_content_hash",
            name="uq_evaluations_snapshot",
        ),
    )

    id: str = Field(default_factory=new_id, primary_key=True)
    profile_id: str = Field(foreign_key="profiles.id", index=True)
    profile_version_id: str = Field(foreign_key="profile_versions.id", index=True)
    job_id: str = Field(foreign_key="jobs.id", index=True)
    score: int | None = Field(default=None, ge=0, le=100)
    decision: str = Field(max_length=40)
    reason: str | None = Field(default=None, max_length=200)
    breakdown: dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    scorer_version: str = Field(default="1", max_length=20)
    job_content_hash: str | None = Field(default=None, max_length=64)
    created_at: datetime = Field(default_factory=utc_now, nullable=False)


class EvaluationAlias(SQLModel, table=True):
    __tablename__ = "evaluation_aliases"

    alias_id: str = Field(primary_key=True)
    evaluation_id: str = Field(foreign_key="evaluations.id", index=True)


class GeneratedResume(SQLModel, table=True):
    __tablename__ = "generated_resumes"

    id: str = Field(default_factory=new_id, primary_key=True)
    evaluation_id: str = Field(foreign_key="evaluations.id", index=True)
    profile_id: str = Field(foreign_key="profiles.id", index=True)
    profile_version_id: str = Field(foreign_key="profile_versions.id", index=True)
    job_id: str = Field(foreign_key="jobs.id", index=True)
    storage_key: str = Field(unique=True, min_length=1, max_length=100)
    sha256: str = Field(min_length=64, max_length=64)
    byte_size: int = Field(ge=1)
    generator_version: str = Field(default="1", max_length=20)
    created_at: datetime = Field(default_factory=utc_now, nullable=False)


class ScreeningAnswerDraft(SQLModel, table=True):
    __tablename__ = "screening_answer_drafts"

    id: str = Field(default_factory=new_id, primary_key=True)
    evaluation_id: str = Field(foreign_key="evaluations.id", index=True)
    profile_id: str = Field(foreign_key="profiles.id", index=True)
    profile_version_id: str = Field(foreign_key="profile_versions.id", index=True)
    job_id: str = Field(foreign_key="jobs.id", index=True)
    question: str = Field(max_length=500)
    answer: str = Field(max_length=2000)
    answer_hash: str = Field(min_length=64, max_length=64)
    generator_version: str = Field(default="1", max_length=20)
    created_at: datetime = Field(default_factory=utc_now, nullable=False)


class Application(SQLModel, table=True):
    __tablename__ = "applications"
    __table_args__ = (UniqueConstraint("profile_id", "job_id"),)

    id: str = Field(default_factory=new_id, primary_key=True)
    profile_id: str = Field(foreign_key="profiles.id", index=True)
    profile_version_id: str = Field(foreign_key="profile_versions.id", index=True)
    job_id: str = Field(foreign_key="jobs.id", index=True)
    evaluation_id: str = Field(foreign_key="evaluations.id", index=True)
    platform: str = Field(index=True, min_length=1, max_length=40)
    resume_id: str | None = Field(default=None, foreign_key="generated_resumes.id", index=True)
    status: ApplicationStatus = Field(default=ApplicationStatus.READY, sa_column=Column(String(40), nullable=False, index=True))
    submission_date_local: date | None = Field(default=None, index=True)
    reservation_at: datetime | None = Field(default=None)
    lease_token: str | None = Field(default=None, max_length=64)
    lease_expires_at: datetime | None = Field(default=None)
    attempt_count: int = Field(default=0, ge=0)
    external_reference: str | None = Field(default=None, max_length=200)
    submitted_at: datetime | None = Field(default=None)
    last_error_code: str | None = Field(default=None, max_length=100)
    updated_at: datetime = Field(default_factory=utc_now, nullable=False)
    created_at: datetime = Field(default_factory=utc_now, nullable=False)


class SubmissionAttempt(SQLModel, table=True):
    __tablename__ = "submission_attempts"
    __table_args__ = (UniqueConstraint("application_id", "number"),)

    id: str = Field(default_factory=new_id, primary_key=True)
    application_id: str = Field(foreign_key="applications.id", index=True)
    number: int = Field(ge=1)
    lease_token: str = Field(max_length=64)
    outcome: str = Field(default="iniciada", max_length=40)
    external_reference: str | None = Field(default=None, max_length=200)
    error_code: str | None = Field(default=None, max_length=100)
    started_at: datetime = Field(default_factory=utc_now, nullable=False)
    finished_at: datetime | None = Field(default=None)


class AuditLog(SQLModel, table=True):
    __tablename__ = "audit_logs"

    id: str = Field(default_factory=new_id, primary_key=True)
    profile_id: str = Field(foreign_key="profiles.id", index=True)
    profile_version_id: str | None = Field(default=None, foreign_key="profile_versions.id")
    job_id: str | None = Field(default=None, foreign_key="jobs.id", index=True)
    event_type: str = Field(max_length=80)
    automatic_submission_succeeded: bool = Field(default=False)
    payload: dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    occurred_at: datetime = Field(default_factory=utc_now, nullable=False, index=True)


class ManualReviewItem(SQLModel, table=True):
    __tablename__ = "manual_review_items"
    __table_args__ = (UniqueConstraint("profile_id", "idempotency_key"),)

    id: str = Field(default_factory=new_id, primary_key=True)
    profile_id: str = Field(foreign_key="profiles.id", index=True)
    job_id: str | None = Field(default=None, foreign_key="jobs.id", index=True)
    reason: ManualReviewReason = Field(sa_column=Column(String(50), nullable=False))
    status: ManualReviewStatus = Field(default=ManualReviewStatus.PENDING, sa_column=Column(String(20), nullable=False))
    idempotency_key: str = Field(min_length=1, max_length=200)
    details: dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))
    created_at: datetime = Field(default_factory=utc_now, nullable=False)
    decided_at: datetime | None = Field(default=None)
