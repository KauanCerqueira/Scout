from __future__ import annotations

from datetime import datetime
from uuid import uuid4
import json

import keyring

from fastapi import BackgroundTasks, Depends, FastAPI, File, HTTPException, Request, Response, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sqlmodel import Session, delete, select

from .core.db import get_session
from .core.constants import SUPPORTED_PLATFORMS
from .core.models import AuditLog, Profile, ProfilePlatformConfig, Subscription, UsageEvent, User, UserSession
from .core.auth import (
    authenticate_user,
    current_user_optional,
    end_session,
    register_user,
    require_current_user,
    start_session,
)
from .core.schemas import (
    ProfileDraftCreate,
    ProfileRead,
    ProfileVersionRead,
    ProfileSettingsRead,
    ProfileSettingsUpdate,
    ProfileVersionCreate,
    DailyLimitUpdate,
    KillSwitchUpdate,
    ManualReviewCreate,
    ManualReviewRead,
    SafetyRead,
    ChallengeOutcome,
    ChallengeRegister,
    DailyDigestRead,
    SourceHealthRead,
    SourceHealthUpdate,
    OnboardingAnswerUpdate,
    OnboardingConfirm,
    OnboardingSessionCreate,
    OnboardingSessionRead,
    SalaryResearchRequest,
    EvaluationCreate,
    EvaluationRead,
    MaterialCreate,
    MaterialsRead,
    ApplicationCreate,
    ApplicationRead,
    PlatformConfigRead,
    PlatformConfigUpdate,
    ManualJobCreate,
    PlatformCredentialWrite,
    DiscoveryRunRead,
    OpportunityRead,
    ApplicationSummaryRead,
    LoginCreate,
    RegisterCreate,
    SubscriptionRead,
    UsageSummaryRead,
    UserRead,
)
from .core.submission import prepare_application
from .core.evaluation_service import evaluate_job, generate_materials, get_resume_for_profile
from .core.onboarding import (
    confirm_session,
    create_session,
    delete_profile,
    discard_session,
    get_session_or_404,
    list_sessions,
    research_salary,
    save_answers,
    suggest_careers,
    upload_resume,
)
from .core.safety import (
    decide_manual_review,
    enqueue_manual_review,
    list_manual_reviews,
    safety_summary,
    set_daily_limit,
    set_kill_switch,
    daily_digest,
    get_source_health,
    register_authentication_challenge,
    update_source_health,
)
from .core.services import (
    create_draft,
    create_profile_version,
    get_profile,
    get_settings,
    list_profiles,
    list_profile_versions,
    update_settings,
)
from .core.discovery_service import (
    create_discovery_run,
    get_discovery_run,
    get_opportunity,
    latest_discovery_run,
    list_applications,
    list_opportunities,
)
from .workers.tasks import discover_profile_run
from .core.saas import (
    activate_local_subscription,
    ensure_discovery_allowed,
    profile_for_user,
    profile_id_for_user,
    record_usage,
    subscription_for_user,
    usage_for_user,
)


def enforce_profile_ownership(
    request: Request,
    user: User | None = Depends(current_user_optional),
    session: Session = Depends(get_session),
) -> None:
    if not request.url.path.startswith("/profiles"):
        return
    if getattr(request.app.state, "allow_legacy_unowned_profiles", False):
        return
    profile_id = request.path_params.get("profile_id")
    if profile_id is None:
        raise HTTPException(status_code=410, detail="Use os endpoints autenticados da sua conta")
    profile = session.get(Profile, profile_id)
    if profile is None:
        return
    if user is None:
        raise HTTPException(status_code=401, detail="Entre na sua conta para continuar")
    if profile.user_id != user.id:
        raise HTTPException(status_code=403, detail="Este perfil não pertence à sua conta")


app = FastAPI(
    title="Scout API",
    version="0.1.0",
    dependencies=[Depends(enforce_profile_ownership)],
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "X-Requested-With"],
)


def require_supported_platform(platform: str) -> None:
    if platform not in SUPPORTED_PLATFORMS:
        raise HTTPException(status_code=422, detail="Plataforma fora do MVP")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/auth/register", response_model=UserRead, status_code=201)
def register(
    data: RegisterCreate,
    response: Response,
    session: Session = Depends(get_session),
) -> UserRead:
    user = register_user(session, data.name, data.email, data.password)
    start_session(session, user, response)
    return UserRead(id=user.id, name=user.name, email=user.email, status=str(user.status))


@app.post("/auth/login", response_model=UserRead)
def login(
    data: LoginCreate,
    response: Response,
    session: Session = Depends(get_session),
) -> UserRead:
    user = authenticate_user(session, data.email, data.password)
    start_session(session, user, response)
    return UserRead(id=user.id, name=user.name, email=user.email, status=str(user.status))


@app.post("/auth/logout", status_code=204)
def logout(
    request: Request,
    response: Response,
    session: Session = Depends(get_session),
) -> None:
    end_session(session, request, response)


@app.get("/auth/me", response_model=UserRead)
def auth_me(user: User = Depends(require_current_user)) -> UserRead:
    return UserRead(id=user.id, name=user.name, email=user.email, status=str(user.status))


@app.get("/me/profile", response_model=ProfileRead | None)
def my_profile(
    user: User = Depends(require_current_user),
    session: Session = Depends(get_session),
) -> ProfileRead | None:
    return profile_for_user(session, user)


@app.post("/me/onboarding", response_model=OnboardingSessionRead, status_code=201)
def create_my_onboarding(
    data: OnboardingSessionCreate,
    user: User = Depends(require_current_user),
    session: Session = Depends(get_session),
) -> OnboardingSessionRead:
    return create_session(session, data, user.id)


@app.get("/me/subscription", response_model=SubscriptionRead)
def my_subscription(
    user: User = Depends(require_current_user),
    session: Session = Depends(get_session),
) -> SubscriptionRead:
    return subscription_for_user(session, user)


@app.get("/me/usage", response_model=UsageSummaryRead)
def my_usage(
    user: User = Depends(require_current_user),
    session: Session = Depends(get_session),
) -> UsageSummaryRead:
    return usage_for_user(session, user)


@app.post("/me/subscription/activate-local", response_model=SubscriptionRead)
def activate_my_local_subscription(
    user: User = Depends(require_current_user),
    session: Session = Depends(get_session),
) -> SubscriptionRead:
    return activate_local_subscription(session, user)


@app.delete("/me", status_code=204)
def delete_my_account(
    response: Response,
    user: User = Depends(require_current_user),
    session: Session = Depends(get_session),
) -> None:
    profile = profile_for_user(session, user)
    if profile is not None:
        delete_profile(session, profile.id)
    session.exec(delete(UsageEvent).where(UsageEvent.user_id == user.id))
    session.exec(delete(Subscription).where(Subscription.user_id == user.id))
    session.exec(delete(UserSession).where(UserSession.user_id == user.id))
    stored = session.get(User, user.id)
    if stored is not None:
        session.delete(stored)
    session.commit()
    response.delete_cookie("scout_session", path="/")


@app.post("/me/discovery-runs", response_model=DiscoveryRunRead, status_code=202)
def create_my_discovery_run(
    background_tasks: BackgroundTasks,
    user: User = Depends(require_current_user),
    session: Session = Depends(get_session),
):
    profile_id = profile_id_for_user(session, user)
    ensure_discovery_allowed(session, user, profile_id)
    run, created = create_discovery_run(session, profile_id)
    if created:
        background_tasks.add_task(discover_profile_run, run.id)
    record_usage(session, user.id, profile_id, "discovery_runs", f"discovery:{run.id}")
    return run


@app.get("/me/discovery-runs/latest", response_model=DiscoveryRunRead | None)
def latest_my_discovery_run(
    user: User = Depends(require_current_user),
    session: Session = Depends(get_session),
):
    return latest_discovery_run(session, profile_id_for_user(session, user))


@app.get("/me/discovery-runs/{run_id}", response_model=DiscoveryRunRead)
def get_my_discovery_run(
    run_id: str,
    user: User = Depends(require_current_user),
    session: Session = Depends(get_session),
):
    return get_discovery_run(session, profile_id_for_user(session, user), run_id)


@app.get("/me/opportunities", response_model=list[OpportunityRead])
def my_opportunities(
    user: User = Depends(require_current_user),
    session: Session = Depends(get_session),
):
    return list_opportunities(session, profile_id_for_user(session, user))


@app.get("/me/applications", response_model=list[ApplicationSummaryRead])
def my_applications(
    user: User = Depends(require_current_user),
    session: Session = Depends(get_session),
):
    return list_applications(session, profile_id_for_user(session, user))


@app.post("/profiles/{profile_id}/evaluations", response_model=EvaluationRead, status_code=201)
def create_evaluation(profile_id: str, data: EvaluationCreate, session: Session = Depends(get_session)):
    return evaluate_job(session, profile_id, data)


@app.post("/profiles/{profile_id}/manual-jobs", response_model=EvaluationRead, status_code=201)
def create_manual_job(profile_id: str, data: ManualJobCreate, session: Session = Depends(get_session)):
    return evaluate_job(session, profile_id, EvaluationCreate(job={"source": "linkedin_manual", "url": f"manual://linkedin/{uuid4()}", **data.model_dump()}))


@app.post("/profiles/{profile_id}/evaluations/{evaluation_id}/materials", response_model=MaterialsRead, status_code=201)
def create_materials(profile_id: str, evaluation_id: str, data: MaterialCreate, session: Session = Depends(get_session)):
    resume, answers = generate_materials(session, profile_id, evaluation_id, data)
    return {"resume": resume, "answers": answers}


@app.get("/profiles/{profile_id}/resumes/{resume_id}/download")
def download_resume(profile_id: str, resume_id: str, session: Session = Depends(get_session)):
    _, path = get_resume_for_profile(session, profile_id, resume_id)
    return FileResponse(path, media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document", filename="curriculo-scout.docx")


@app.post("/profiles/{profile_id}/applications", response_model=ApplicationRead, status_code=201)
def create_application(profile_id: str, data: ApplicationCreate, session: Session = Depends(get_session)):
    return prepare_application(session, profile_id, data)


@app.get("/profiles/{profile_id}/applications", response_model=list[ApplicationSummaryRead])
def read_applications(profile_id: str, session: Session = Depends(get_session)):
    return list_applications(session, profile_id)


@app.post("/profiles/{profile_id}/discovery-runs", response_model=DiscoveryRunRead, status_code=202)
def create_profile_discovery_run(
    profile_id: str,
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_session),
):
    run, created = create_discovery_run(session, profile_id)
    if created:
        background_tasks.add_task(discover_profile_run, run.id)
    return run


@app.get("/profiles/{profile_id}/discovery-runs/latest", response_model=DiscoveryRunRead | None)
def read_latest_profile_discovery_run(profile_id: str, session: Session = Depends(get_session)):
    return latest_discovery_run(session, profile_id)


@app.get("/profiles/{profile_id}/discovery-runs/{run_id}", response_model=DiscoveryRunRead)
def read_profile_discovery_run(profile_id: str, run_id: str, session: Session = Depends(get_session)):
    return get_discovery_run(session, profile_id, run_id)


@app.get("/profiles/{profile_id}/opportunities", response_model=list[OpportunityRead])
def read_opportunities(
    profile_id: str,
    include_manual: bool = False,
    limit: int = 100,
    session: Session = Depends(get_session),
):
    return list_opportunities(
        session,
        profile_id,
        include_manual=include_manual,
        limit=min(max(1, limit), 200),
    )


@app.get("/profiles/{profile_id}/opportunities/{evaluation_id}", response_model=OpportunityRead)
def read_opportunity(profile_id: str, evaluation_id: str, session: Session = Depends(get_session)):
    return get_opportunity(session, profile_id, evaluation_id)


@app.get("/profiles/{profile_id}/platforms", response_model=list[PlatformConfigRead])
def read_platforms(profile_id: str, session: Session = Depends(get_session)):
    get_profile(session, profile_id)
    return session.exec(select(ProfilePlatformConfig).where(ProfilePlatformConfig.profile_id == profile_id).order_by(ProfilePlatformConfig.platform)).all()


@app.patch("/profiles/{profile_id}/platforms/{platform}", response_model=PlatformConfigRead)
def patch_platform(profile_id: str, platform: str, data: PlatformConfigUpdate, session: Session = Depends(get_session)):
    require_supported_platform(platform)
    get_profile(session, profile_id)
    config = session.exec(select(ProfilePlatformConfig).where(ProfilePlatformConfig.profile_id == profile_id, ProfilePlatformConfig.platform == platform)).first()
    if config is None:
        config = ProfilePlatformConfig(profile_id=profile_id, platform=platform)
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(config, field, value)
    session.add(config)
    session.add(AuditLog(profile_id=profile_id, event_type="plataforma_configurada", payload={"platform": platform, **data.model_dump(exclude_none=True)}))
    session.commit()
    session.refresh(config)
    return config


@app.put("/profiles/{profile_id}/platforms/{platform}/credential", response_model=PlatformConfigRead)
def save_platform_credential(profile_id: str, platform: str, data: PlatformCredentialWrite, session: Session = Depends(get_session)):
    require_supported_platform(platform)
    get_profile(session, profile_id)
    keyring.set_password(f"scout:{profile_id}:{platform}", "credential", json.dumps(data.model_dump()))
    config = session.exec(select(ProfilePlatformConfig).where(ProfilePlatformConfig.profile_id == profile_id, ProfilePlatformConfig.platform == platform)).first()
    if config is None:
        config = ProfilePlatformConfig(profile_id=profile_id, platform=platform)
    config.account_configured = True
    session.add(config)
    session.add(AuditLog(profile_id=profile_id, event_type="credencial_plataforma_configurada", payload={"platform": platform}))
    session.commit()
    session.refresh(config)
    return config


@app.post("/profiles", response_model=ProfileRead, status_code=201)
def create_profile_draft(data: ProfileDraftCreate, session: Session = Depends(get_session)) -> ProfileRead:
    return create_draft(session, data)


@app.post("/profiles/onboarding", response_model=OnboardingSessionRead, status_code=201)
def create_onboarding(data: OnboardingSessionCreate, session: Session = Depends(get_session)) -> OnboardingSessionRead:
    return create_session(session, data)


@app.get("/profiles/{profile_id}/onboarding/{onboarding_id}", response_model=OnboardingSessionRead)
def read_onboarding(profile_id: str, onboarding_id: str, session: Session = Depends(get_session)) -> OnboardingSessionRead:
    return get_session_or_404(session, profile_id, onboarding_id)


@app.delete("/profiles/{profile_id}/onboarding/{onboarding_id}", status_code=204)
def delete_onboarding(profile_id: str, onboarding_id: str, session: Session = Depends(get_session)) -> None:
    discard_session(session, profile_id, onboarding_id)


@app.get("/profiles/{profile_id}/onboarding", response_model=list[OnboardingSessionRead])
def read_onboarding_sessions(profile_id: str, session: Session = Depends(get_session)) -> list[OnboardingSessionRead]:
    return list_sessions(session, profile_id)


@app.post("/profiles/{profile_id}/onboarding/{onboarding_id}/resume", response_model=OnboardingSessionRead)
async def upload_onboarding_resume(profile_id: str, onboarding_id: str, file: UploadFile = File(...), session: Session = Depends(get_session)) -> OnboardingSessionRead:
    return upload_resume(session, profile_id, onboarding_id, file.filename or "curriculo", file.content_type or "", await file.read())


@app.put("/profiles/{profile_id}/onboarding/{onboarding_id}/answers", response_model=OnboardingSessionRead)
def update_onboarding_answers(profile_id: str, onboarding_id: str, data: OnboardingAnswerUpdate, session: Session = Depends(get_session)) -> OnboardingSessionRead:
    return save_answers(session, profile_id, onboarding_id, data)


@app.post("/profiles/{profile_id}/onboarding/{onboarding_id}/career-suggestions", response_model=OnboardingSessionRead)
def create_career_suggestions(profile_id: str, onboarding_id: str, session: Session = Depends(get_session)) -> OnboardingSessionRead:
    return suggest_careers(session, profile_id, onboarding_id)


@app.post("/profiles/{profile_id}/onboarding/{onboarding_id}/salary-research", response_model=OnboardingSessionRead)
def create_salary_research(profile_id: str, onboarding_id: str, data: SalaryResearchRequest, session: Session = Depends(get_session)) -> OnboardingSessionRead:
    return research_salary(session, profile_id, onboarding_id, data)


@app.post("/profiles/{profile_id}/onboarding/{onboarding_id}/confirm", response_model=OnboardingSessionRead)
def confirm_onboarding(profile_id: str, onboarding_id: str, data: OnboardingConfirm, session: Session = Depends(get_session)) -> OnboardingSessionRead:
    return confirm_session(session, profile_id, onboarding_id, data)


@app.get("/profiles", response_model=list[ProfileRead])
def read_profiles(session: Session = Depends(get_session)) -> list[ProfileRead]:
    return list_profiles(session)


@app.get("/profiles/{profile_id}", response_model=ProfileRead)
def read_profile(profile_id: str, session: Session = Depends(get_session)) -> ProfileRead:
    return get_profile(session, profile_id)


@app.delete("/profiles/{profile_id}", status_code=204)
def delete_profile_route(profile_id: str, session: Session = Depends(get_session)) -> None:
    delete_profile(session, profile_id)


@app.get("/profiles/{profile_id}/versions", response_model=list[ProfileVersionRead])
def read_profile_versions(profile_id: str, session: Session = Depends(get_session)) -> list[ProfileVersionRead]:
    return list_profile_versions(session, profile_id)


@app.put("/profiles/{profile_id}", response_model=ProfileRead)
def version_profile(
    profile_id: str,
    data: ProfileVersionCreate,
    session: Session = Depends(get_session),
) -> ProfileRead:
    return create_profile_version(session, profile_id, data)


@app.get("/profiles/{profile_id}/settings", response_model=ProfileSettingsRead)
def read_profile_settings(profile_id: str, session: Session = Depends(get_session)) -> ProfileSettingsRead:
    return get_settings(session, profile_id)


@app.patch("/profiles/{profile_id}/settings", response_model=ProfileSettingsRead)
def patch_profile_settings(
    profile_id: str,
    data: ProfileSettingsUpdate,
    session: Session = Depends(get_session),
) -> ProfileSettingsRead:
    return update_settings(session, profile_id, data)


@app.get("/profiles/{profile_id}/audit-logs", response_model=list[AuditLog])
def read_audit_logs(profile_id: str, limit: int = 50, offset: int = 0, date_from: datetime | None = None, date_to: datetime | None = None, platform: str | None = None, session: Session = Depends(get_session)) -> list[AuditLog]:
    get_profile(session, profile_id)
    statement = select(AuditLog).where(AuditLog.profile_id == profile_id)
    if date_from:
        statement = statement.where(AuditLog.occurred_at >= date_from)
    if date_to:
        statement = statement.where(AuditLog.occurred_at <= date_to)
    if platform:
        statement = statement.where(AuditLog.payload["platform"].as_string() == platform)
    return session.exec(statement.order_by(AuditLog.occurred_at.desc()).offset(max(0, offset)).limit(min(max(1, limit), 200))).all()


@app.get("/profiles/{profile_id}/safety", response_model=SafetyRead)
def read_safety(profile_id: str, session: Session = Depends(get_session)) -> SafetyRead:
    return safety_summary(session, profile_id)


@app.put("/profiles/{profile_id}/safety/kill-switch", response_model=SafetyRead)
def update_kill_switch(
    profile_id: str,
    data: KillSwitchUpdate,
    session: Session = Depends(get_session),
) -> SafetyRead:
    return set_kill_switch(session, profile_id, data.enabled)


@app.put("/profiles/{profile_id}/safety/daily-limit", response_model=SafetyRead)
def update_daily_limit(
    profile_id: str,
    data: DailyLimitUpdate,
    session: Session = Depends(get_session),
) -> SafetyRead:
    return set_daily_limit(session, profile_id, data.limit)


@app.post("/profiles/{profile_id}/manual-review", response_model=ManualReviewRead, status_code=201)
def create_manual_review(
    profile_id: str,
    data: ManualReviewCreate,
    session: Session = Depends(get_session),
) -> ManualReviewRead:
    return enqueue_manual_review(session, profile_id, data)


@app.get("/profiles/{profile_id}/manual-review", response_model=list[ManualReviewRead])
def read_manual_review(
    profile_id: str, reason: str | None = None, session: Session = Depends(get_session)
) -> list[ManualReviewRead]:
    return list_manual_reviews(session, profile_id, reason)


@app.post("/profiles/{profile_id}/manual-review/{item_id}/approve", response_model=ManualReviewRead)
def approve_manual_review(
    profile_id: str, item_id: str, session: Session = Depends(get_session)
) -> ManualReviewRead:
    return decide_manual_review(session, profile_id, item_id, approved=True)


@app.post("/profiles/{profile_id}/manual-review/{item_id}/reject", response_model=ManualReviewRead)
def reject_manual_review(
    profile_id: str, item_id: str, session: Session = Depends(get_session)
) -> ManualReviewRead:
    return decide_manual_review(session, profile_id, item_id, approved=False)


@app.get("/profiles/{profile_id}/digest", response_model=DailyDigestRead)
def read_daily_digest(profile_id: str, session: Session = Depends(get_session)) -> DailyDigestRead:
    return daily_digest(session, profile_id)


@app.get("/sources/{platform}/health", response_model=SourceHealthRead)
def read_source_health(platform: str, session: Session = Depends(get_session)) -> SourceHealthRead:
    require_supported_platform(platform)
    return get_source_health(session, platform)


@app.put("/sources/{platform}/health", response_model=SourceHealthRead)
def set_source_health(
    platform: str,
    data: SourceHealthUpdate,
    session: Session = Depends(get_session),
) -> SourceHealthRead:
    require_supported_platform(platform)
    return update_source_health(session, platform, data)


@app.post("/profiles/{profile_id}/authentication-challenges", response_model=ChallengeOutcome)
def create_authentication_challenge(
    profile_id: str,
    data: ChallengeRegister,
    session: Session = Depends(get_session),
) -> ChallengeOutcome:
    require_supported_platform(data.platform)
    return register_authentication_challenge(session, profile_id, data)
