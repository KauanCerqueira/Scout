from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .models import (
    ApplicationMode,
    ManualReviewReason,
    ManualReviewStatus,
    OnboardingStage,
    ProfileStatus,
)


class ProfileDraftCreate(BaseModel):
    label: str = Field(min_length=1, max_length=120)
    profession: str = Field(min_length=1, max_length=120)
    target_roles: list[str] = Field(default_factory=list)
    locations: list[str] = Field(default_factory=list)
    work_models: list[str] = Field(default_factory=list)
    known_gaps: list[str] = Field(default_factory=list)
    salary_min_brl: int | None = Field(default=None, ge=0)
    salary_max_brl: int | None = Field(default=None, ge=0)
    attributes: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_salary_range(self) -> "ProfileDraftCreate":
        if (
            self.salary_min_brl is not None
            and self.salary_max_brl is not None
            and self.salary_min_brl > self.salary_max_brl
        ):
            raise ValueError("salary_min_brl não pode exceder salary_max_brl")
        return self


class ProfileSettingsUpdate(BaseModel):
    application_mode: ApplicationMode | None = None
    score_threshold: int | None = Field(default=None, ge=0, le=100)
    daily_submission_limit: int | None = Field(default=None, ge=0)
    kill_switch_enabled: bool | None = None


class ProfileVersionCreate(ProfileDraftCreate):
    pass


class ProfileRead(BaseModel):
    id: str
    status: ProfileStatus
    current_version_id: str | None
    label: str
    profession: str
    version_number: int


class ProfileVersionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    profile_id: str
    number: int
    label: str
    profession: str
    target_roles: list[str]
    locations: list[str]
    work_models: list[str]
    known_gaps: list[str]
    salary_min_brl: int | None
    salary_max_brl: int | None
    attributes: dict[str, Any]
    confirmed_at: datetime | None
    created_at: datetime


class ProfileSettingsRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    profile_id: str
    application_mode: ApplicationMode
    score_threshold: int
    daily_submission_limit: int
    kill_switch_enabled: bool


class SafetyRead(BaseModel):
    profile_id: str
    kill_switch_enabled: bool
    daily_submission_limit: int
    automatic_submissions_today: int
    remaining_submissions_today: int


class KillSwitchUpdate(BaseModel):
    enabled: bool


class DailyLimitUpdate(BaseModel):
    limit: int = Field(ge=0)


class ManualReviewCreate(BaseModel):
    reason: ManualReviewReason
    job_id: str | None = None
    idempotency_key: str = Field(min_length=1, max_length=200)
    details: dict[str, Any] = Field(default_factory=dict)


class ManualReviewRead(BaseModel):
    id: str
    profile_id: str
    job_id: str | None
    reason: ManualReviewReason
    status: ManualReviewStatus
    idempotency_key: str
    created_at: datetime
    decided_at: datetime | None


class DailyDigestRead(BaseModel):
    profile_id: str
    automatic_submissions: int
    by_platform: dict[str, int]


class SourceHealthRead(BaseModel):
    platform: str
    active: bool
    disabled_reason: str | None


class SourceHealthUpdate(BaseModel):
    active: bool
    reason: str | None = Field(default=None, max_length=200)


class ChallengeRegister(BaseModel):
    platform: str = Field(min_length=1, max_length=40)
    challenge_type: str = Field(min_length=1, max_length=40)


class ChallengeOutcome(BaseModel):
    requires_human_intervention: bool
    automation_disabled: bool
    challenge_count_today: int


class OnboardingSessionCreate(BaseModel):
    label: str = Field(min_length=1, max_length=120)
    profession: str = Field(min_length=1, max_length=120)
    external_processing_notice_shown: bool


class OnboardingAnswerUpdate(BaseModel):
    answers: dict[str, Any]
    confirmed_gap_ids: list[str] = Field(default_factory=list)
    rejected_gap_ids: list[str] = Field(default_factory=list)
    confirmed_known_gaps: list[str] = Field(default_factory=list)


class SalaryResearchRequest(BaseModel):
    target_role: str = Field(min_length=1, max_length=120)
    location: str | None = Field(default=None, max_length=160)


class OnboardingConfirm(BaseModel):
    label: str = Field(min_length=1, max_length=120)
    profession: str = Field(min_length=1, max_length=120)
    target_roles: list[str] = Field(min_length=1)
    locations: list[str] = Field(min_length=1)
    work_models: list[str] = Field(min_length=1)
    salary_min_brl: int = Field(ge=0)
    salary_max_brl: int = Field(ge=0)
    application_mode: ApplicationMode
    confirmed_gap_ids: list[str] = Field(default_factory=list)
    attributes: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_salary_range(self) -> "OnboardingConfirm":
        if self.salary_min_brl > self.salary_max_brl:
            raise ValueError("salary_min_brl nÃ£o pode exceder salary_max_brl")
        return self


class OnboardingSessionRead(BaseModel):
    id: str
    profile_id: str
    stage: OnboardingStage
    external_processing_notice_at: datetime | None
    extracted_proposal: dict[str, Any]
    questions: list[dict[str, Any]]
    answers: dict[str, Any]
    salary_research: dict[str, Any]
    last_error: str | None


class JobCreate(BaseModel):
    source: str = Field(min_length=1, max_length=40)
    url: str = Field(min_length=1, max_length=2048)
    title: str = Field(min_length=1, max_length=300)
    location: str | None = Field(default=None, max_length=160)
    work_model: str | None = Field(default=None, max_length=40)
    description: str = Field(min_length=1)
    salary_min_brl: int | None = Field(default=None, ge=0)
    salary_max_brl: int | None = Field(default=None, ge=0)


class EvaluationCreate(BaseModel):
    job: JobCreate


class EvaluationRead(BaseModel):
    id: str
    profile_id: str
    profile_version_id: str
    job_id: str
    score: int | None
    decision: str
    reason: str | None
    breakdown: dict[str, Any]


class MaterialCreate(BaseModel):
    screening_questions: list[str] = Field(default_factory=list, max_length=20)


class ResumeRead(BaseModel):
    id: str
    evaluation_id: str
    profile_id: str
    profile_version_id: str
    job_id: str
    sha256: str
    byte_size: int


class ScreeningAnswerRead(BaseModel):
    id: str
    question: str
    answer: str
    answer_hash: str


class MaterialsRead(BaseModel):
    resume: ResumeRead
    answers: list[ScreeningAnswerRead]


class ApplicationCreate(BaseModel):
    evaluation_id: str
    platform: str = Field(min_length=1, max_length=40)
    resume_id: str


class ApplicationRead(BaseModel):
    id: str
    profile_id: str
    profile_version_id: str
    job_id: str
    evaluation_id: str
    platform: str
    resume_id: str | None
    status: str
    attempt_count: int
    external_reference: str | None
    last_error_code: str | None


class PlatformConfigUpdate(BaseModel):
    discovery_enabled: bool | None = None
    submission_enabled: bool | None = None


class PlatformConfigRead(BaseModel):
    id: str
    profile_id: str
    platform: str
    discovery_enabled: bool
    submission_enabled: bool
    account_configured: bool
    automation_block_reason: str | None


class ManualJobCreate(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    description: str = Field(min_length=1)
    location: str | None = Field(default=None, max_length=160)
    work_model: str | None = Field(default=None, max_length=40)
    salary_min_brl: int | None = Field(default=None, ge=0)
    salary_max_brl: int | None = Field(default=None, ge=0)


class PlatformCredentialWrite(BaseModel):
    username: str = Field(min_length=1, max_length=300)
    secret: str = Field(min_length=1, max_length=2000)
