from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Literal, Protocol
from uuid import uuid4

import keyring
from fastapi import HTTPException
from sqlmodel import Session, select

from .models import (
    Application,
    ApplicationMode,
    ApplicationStatus,
    AuditLog,
    AuthenticationChallenge,
    Evaluation,
    GeneratedResume,
    Job,
    ManualReviewItem,
    ManualReviewReason,
    Profile,
    ProfilePlatformConfig,
    ProfileSettings,
    ProfileStatus,
    SourceHealth,
    SubmissionAttempt,
)
from .constants import SUPPORTED_PLATFORMS
from .safety import AUTOMATIC_SUBMISSION_EVENT, SAO_PAULO
from .schemas import ApplicationCreate

LEASE_MINUTES = 15
MAX_SAFE_RETRIES = 3
RESERVED_STATUSES = {
    ApplicationStatus.RESERVED,
    ApplicationStatus.SUBMITTING,
    ApplicationStatus.WAITING_HUMAN,
    ApplicationStatus.SUBMITTED,
}


def _utc(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    return value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)


class CredentialProvider(Protocol):
    def available(self, profile_id: str, platform: str) -> bool: ...


class SystemKeyringCredentials:
    def available(self, profile_id: str, platform: str) -> bool:
        try:
            return bool(keyring.get_password(f"scout:{profile_id}:{platform}", "credential"))
        except keyring.errors.KeyringError:
            return False


@dataclass(frozen=True)
class SubmissionResult:
    outcome: Literal["submitted", "human_challenge", "failed_before_submit", "unknown_after_submit"]
    reference: str | None = None
    error_code: str | None = None
    challenge_type: str | None = None


@dataclass(frozen=True)
class SubmissionClaim:
    application: Application
    acquired: bool


class PlatformSubmitter(Protocol):
    def submit(self, application_id: str) -> SubmissionResult: ...


def prepare_application(session: Session, profile_id: str, data: ApplicationCreate) -> Application:
    evaluation = session.get(Evaluation, data.evaluation_id)
    resume = session.get(GeneratedResume, data.resume_id)
    if evaluation is None or evaluation.profile_id != profile_id:
        raise HTTPException(status_code=404, detail="AvaliaÃ§Ã£o nÃ£o encontrada")
    if evaluation.decision != "automatico" or evaluation.reason == "gap_fabricacao":
        raise HTTPException(status_code=409, detail="AvaliaÃ§Ã£o nÃ£o Ã© elegÃ­vel para automaÃ§Ã£o")
    job = session.get(Job, evaluation.job_id)
    if data.platform not in SUPPORTED_PLATFORMS or job is None or job.source != data.platform:
        raise HTTPException(status_code=409, detail="Plataforma de submission invalida para esta vaga")
    if resume is None or resume.profile_id != profile_id or resume.evaluation_id != evaluation.id or resume.profile_version_id != evaluation.profile_version_id:
        raise HTTPException(status_code=409, detail="CurrÃ­culo nÃ£o pertence Ã  avaliaÃ§Ã£o")
    existing = session.exec(select(Application).where(Application.profile_id == profile_id, Application.job_id == evaluation.job_id)).first()
    if existing is not None:
        return existing
    application = Application(profile_id=profile_id, profile_version_id=evaluation.profile_version_id, job_id=evaluation.job_id, evaluation_id=evaluation.id, platform=data.platform, resume_id=resume.id)
    session.add(application)
    session.commit()
    session.refresh(application)
    return application


def _manual(session: Session, app: Application, reason: ManualReviewReason, code: str) -> None:
    app.status = ApplicationStatus.MANUAL_REVIEW
    app.last_error_code = code
    app.lease_token = None
    app.lease_expires_at = None
    app.updated_at = datetime.now(UTC)
    existing = session.exec(select(ManualReviewItem).where(ManualReviewItem.profile_id == app.profile_id, ManualReviewItem.idempotency_key == f"submission:{app.id}:{code}")).first()
    if existing is None:
        session.add(ManualReviewItem(profile_id=app.profile_id, job_id=app.job_id, reason=reason, idempotency_key=f"submission:{app.id}:{code}", details={"application_id": app.id, "platform": app.platform}))


def _claim_submission(session: Session, application_id: str, credentials: CredentialProvider, now: datetime | None = None) -> SubmissionClaim:
    now = now or datetime.now(UTC)
    session.rollback()
    session.connection().exec_driver_sql("BEGIN IMMEDIATE")
    app = session.get(Application, application_id)
    if app is None:
        session.rollback()
        raise HTTPException(status_code=404, detail="Candidatura nÃ£o encontrada")
    if app.status in {ApplicationStatus.SUBMITTED, ApplicationStatus.UNKNOWN, ApplicationStatus.MANUAL_REVIEW, ApplicationStatus.FAILED, ApplicationStatus.CANCELLED}:
        session.commit()
        return SubmissionClaim(app, False)
    if app.status in {ApplicationStatus.SUBMITTING, ApplicationStatus.WAITING_HUMAN}:
        if _utc(app.lease_expires_at) is None or _utc(app.lease_expires_at) < now:
            _manual(session, app, ManualReviewReason.SUBMISSION_UNKNOWN, "submissao_status_desconhecido")
            app.status = ApplicationStatus.UNKNOWN
            session.add(app)
        session.commit()
        return SubmissionClaim(app, False)
    if app.status == ApplicationStatus.RESERVED and _utc(app.lease_expires_at) is not None and _utc(app.lease_expires_at) >= now:
        session.commit()
        return SubmissionClaim(app, False)
    if app.status == ApplicationStatus.RESERVED:
        app.status = ApplicationStatus.READY
        app.submission_date_local = None
        app.lease_token = None
        app.lease_expires_at = None
    profile = session.get(Profile, app.profile_id)
    settings = session.get(ProfileSettings, app.profile_id)
    config = session.exec(select(ProfilePlatformConfig).where(ProfilePlatformConfig.profile_id == app.profile_id, ProfilePlatformConfig.platform == app.platform)).first()
    source = session.get(SourceHealth, app.platform)
    checks: list[tuple[bool, ManualReviewReason, str]] = [
        (profile is not None and profile.status == ProfileStatus.ACTIVE, ManualReviewReason.SUBMISSION_FAILED, "perfil_rascunho"),
        (settings is not None and settings.application_mode == ApplicationMode.AUTOMATIC, ManualReviewReason.PROFILE_MANUAL, "perfil_manual"),
        (settings is not None and not settings.kill_switch_enabled, ManualReviewReason.KILL_SWITCH_ACTIVE, "kill_switch_ativo"),
        (source is None or source.active, ManualReviewReason.SOURCE_INACTIVE, "fonte_inativa"),
        (config is not None and config.submission_enabled, ManualReviewReason.PLATFORM_DISABLED, "plataforma_desabilitada"),
        (config is not None and config.account_configured and credentials.available(app.profile_id, app.platform), ManualReviewReason.ACCOUNT_NOT_CONFIGURED, "conta_nao_configurada"),
    ]
    for passed, reason, code in checks:
        if not passed:
            _manual(session, app, reason, code)
            session.add(app)
            session.commit()
            return SubmissionClaim(app, False)
    local_date = now.astimezone(SAO_PAULO).date()
    reserved = session.exec(select(Application).where(Application.profile_id == app.profile_id, Application.submission_date_local == local_date, Application.status.in_(RESERVED_STATUSES))).all()
    if settings is None or len(reserved) >= settings.daily_submission_limit:
        _manual(session, app, ManualReviewReason.DAILY_LIMIT_REACHED, "teto_diario_atingido")
        session.add(app)
        session.commit()
        return SubmissionClaim(app, False)
    token = uuid4().hex
    app.status = ApplicationStatus.RESERVED
    app.submission_date_local = local_date
    app.reservation_at = now
    app.lease_token = token
    app.lease_expires_at = now + timedelta(minutes=LEASE_MINUTES)
    app.attempt_count += 1
    app.updated_at = now
    session.add_all([app, SubmissionAttempt(application_id=app.id, number=app.attempt_count, lease_token=token)])
    session.commit()
    session.refresh(app)
    return SubmissionClaim(app, True)


def claim_submission(session: Session, application_id: str, credentials: CredentialProvider, now: datetime | None = None) -> SubmissionClaim:
    return _claim_submission(session, application_id, credentials, now)


def mark_submitting(session: Session, application_id: str, lease_token: str, credentials: CredentialProvider) -> Application:
    session.rollback()
    session.connection().exec_driver_sql("BEGIN IMMEDIATE")
    app = session.get(Application, application_id)
    if app is None or app.lease_token != lease_token or app.status != ApplicationStatus.RESERVED:
        session.rollback()
        raise HTTPException(status_code=409, detail="Lease de candidatura invÃ¡lida")
    now = datetime.now(UTC)
    profile = session.get(Profile, app.profile_id)
    settings = session.get(ProfileSettings, app.profile_id)
    config = session.exec(select(ProfilePlatformConfig).where(ProfilePlatformConfig.profile_id == app.profile_id, ProfilePlatformConfig.platform == app.platform)).first()
    source = session.get(SourceHealth, app.platform)
    lease_expired = _utc(app.lease_expires_at) is None or _utc(app.lease_expires_at) < now
    failure: tuple[ManualReviewReason, str] | None = None
    if profile is None or profile.status != ProfileStatus.ACTIVE:
        failure = (ManualReviewReason.SUBMISSION_FAILED, "perfil_rascunho")
    elif settings is None or settings.application_mode != ApplicationMode.AUTOMATIC:
        failure = (ManualReviewReason.PROFILE_MANUAL, "perfil_manual")
    elif settings.kill_switch_enabled:
        failure = (ManualReviewReason.KILL_SWITCH_ACTIVE, "kill_switch_ativo")
    elif source is not None and not source.active:
        failure = (ManualReviewReason.SOURCE_INACTIVE, "fonte_inativa")
    elif config is None or not config.submission_enabled:
        failure = (ManualReviewReason.PLATFORM_DISABLED, "plataforma_desabilitada")
    elif not config.account_configured or not credentials.available(app.profile_id, app.platform):
        failure = (ManualReviewReason.ACCOUNT_NOT_CONFIGURED, "conta_nao_configurada")
    else:
        local_date = now.astimezone(SAO_PAULO).date()
        reserved = session.exec(
            select(Application).where(
                Application.profile_id == app.profile_id,
                Application.submission_date_local == local_date,
                Application.status.in_(RESERVED_STATUSES),
            )
        ).all()
        if len(reserved) > settings.daily_submission_limit:
            failure = (ManualReviewReason.DAILY_LIMIT_REACHED, "teto_diario_atingido")

    if lease_expired:
        app.status = ApplicationStatus.READY
        app.submission_date_local = None
        app.lease_token = None
        app.lease_expires_at = None
        app.last_error_code = "lease_expirado_pre_envio"
    elif failure is not None:
        _manual(session, app, *failure)
    else:
        app.status = ApplicationStatus.SUBMITTING
        app.updated_at = now
    session.add(app)
    session.commit()
    return app


def finalize_submission(session: Session, application_id: str, lease_token: str, result: SubmissionResult) -> Application:
    session.rollback()
    session.connection().exec_driver_sql("BEGIN IMMEDIATE")
    app = session.get(Application, application_id)
    now = datetime.now(UTC)
    if (
        app is None
        or app.lease_token != lease_token
        or app.status != ApplicationStatus.SUBMITTING
        or _utc(app.lease_expires_at) is None
        or _utc(app.lease_expires_at) < now
    ):
        session.rollback()
        raise HTTPException(status_code=409, detail="Lease de candidatura invÃ¡lida")
    attempt = session.exec(select(SubmissionAttempt).where(SubmissionAttempt.application_id == app.id, SubmissionAttempt.number == app.attempt_count)).first()
    if result.outcome == "submitted":
        app.status = ApplicationStatus.SUBMITTED
        app.external_reference = result.reference
        app.submitted_at = now
        session.add(AuditLog(profile_id=app.profile_id, profile_version_id=app.profile_version_id, job_id=app.job_id, event_type=AUTOMATIC_SUBMISSION_EVENT, automatic_submission_succeeded=True, payload={"application_id": app.id, "platform": app.platform, "resume_id": app.resume_id, "external_reference": result.reference}))
    elif result.outcome == "human_challenge":
        local_date = now.astimezone(SAO_PAULO).date()
        challenges = session.exec(select(AuthenticationChallenge).where(AuthenticationChallenge.profile_id == app.profile_id, AuthenticationChallenge.platform == app.platform, AuthenticationChallenge.local_date == local_date)).all()
        ordinal = max((challenge.ordinal for challenge in challenges), default=0) + 1
        session.add(AuthenticationChallenge(profile_id=app.profile_id, platform=app.platform, local_date=local_date, ordinal=ordinal, challenge_type=result.challenge_type or "desafio_autenticacao"))
        if ordinal >= 2:
            config = session.exec(select(ProfilePlatformConfig).where(ProfilePlatformConfig.profile_id == app.profile_id, ProfilePlatformConfig.platform == app.platform)).first()
            if config:
                config.submission_enabled = False
                config.automation_blocked_at = now
                config.automation_block_reason = "captcha_repetido"
                session.add(config)
            _manual(session, app, ManualReviewReason.CAPTCHA_REPEATED, "captcha_repetido")
        else:
            app.status = ApplicationStatus.WAITING_HUMAN
            app.last_error_code = result.challenge_type or "desafio_autenticacao"
    elif result.outcome == "unknown_after_submit":
        app.status = ApplicationStatus.UNKNOWN
        app.last_error_code = result.error_code or "resultado_ambiguo"
        _manual(session, app, ManualReviewReason.SUBMISSION_UNKNOWN, "submissao_status_desconhecido")
        app.status = ApplicationStatus.UNKNOWN
    else:
        app.last_error_code = result.error_code or "falha_pre_envio"
        if app.attempt_count < MAX_SAFE_RETRIES:
            app.status = ApplicationStatus.READY
            app.submission_date_local = None
            app.lease_token = None
            app.lease_expires_at = None
        else:
            _manual(session, app, ManualReviewReason.SUBMISSION_FAILED, "submissao_falhou")
    app.updated_at = now
    if app.status in {
        ApplicationStatus.SUBMITTED,
        ApplicationStatus.UNKNOWN,
        ApplicationStatus.MANUAL_REVIEW,
        ApplicationStatus.FAILED,
        ApplicationStatus.CANCELLED,
    }:
        app.lease_token = None
        app.lease_expires_at = None
    if attempt:
        attempt.outcome = result.outcome
        attempt.external_reference = result.reference
        attempt.error_code = result.error_code
        attempt.finished_at = now
        session.add(attempt)
    session.add(app)
    session.commit()
    session.refresh(app)
    return app


def execute_submission(session: Session, application_id: str, submitter: PlatformSubmitter, credentials: CredentialProvider) -> Application:
    claim = claim_submission(session, application_id, credentials)
    app = claim.application
    if not claim.acquired or app.status != ApplicationStatus.RESERVED or not app.lease_token:
        return app
    token = app.lease_token
    app = mark_submitting(session, app.id, token, credentials)
    if app.status != ApplicationStatus.SUBMITTING:
        return app
    return finalize_submission(session, app.id, token, submitter.submit(app.id))
