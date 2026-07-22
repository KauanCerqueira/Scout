from __future__ import annotations

from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

from fastapi import HTTPException, status
from sqlmodel import Session, select

from .models import (
    AuthenticationChallenge,
    AuditLog,
    ManualReviewItem,
    ManualReviewStatus,
    ProfileSettings,
    ProfilePlatformConfig,
    ProfileStatus,
    SourceHealth,
)
from .schemas import (
    ChallengeOutcome,
    ChallengeRegister,
    DailyDigestRead,
    ManualReviewCreate,
    ManualReviewRead,
    SafetyRead,
    SourceHealthRead,
    SourceHealthUpdate,
)
from .services import get_profile_or_404

SAO_PAULO = ZoneInfo("America/Sao_Paulo")
AUTOMATIC_SUBMISSION_EVENT = "candidatura_automatica_enviada"


def _day_bounds_utc(now: datetime) -> tuple[datetime, datetime]:
    local_now = now.astimezone(SAO_PAULO)
    local_start = local_now.replace(hour=0, minute=0, second=0, microsecond=0)
    return local_start.astimezone(UTC), (local_start + timedelta(days=1)).astimezone(UTC)


def automatic_submissions_today(
    session: Session, profile_id: str, now: datetime | None = None
) -> int:
    now = now or datetime.now(UTC)
    start, end = _day_bounds_utc(now)
    statement = select(AuditLog).where(
        AuditLog.profile_id == profile_id,
        AuditLog.event_type == AUTOMATIC_SUBMISSION_EVENT,
        AuditLog.automatic_submission_succeeded.is_(True),
        AuditLog.occurred_at >= start,
        AuditLog.occurred_at < end,
        AuditLog.occurred_at <= now,
    )
    return len(session.exec(statement).all())


def safety_summary(session: Session, profile_id: str, now: datetime | None = None) -> SafetyRead:
    get_profile_or_404(session, profile_id)
    settings = session.get(ProfileSettings, profile_id)
    if settings is None:
        raise HTTPException(status_code=500, detail="Configuração do perfil ausente")
    used = automatic_submissions_today(session, profile_id, now)
    return SafetyRead(
        profile_id=profile_id,
        kill_switch_enabled=settings.kill_switch_enabled,
        daily_submission_limit=settings.daily_submission_limit,
        automatic_submissions_today=used,
        remaining_submissions_today=max(0, settings.daily_submission_limit - used),
    )


def set_kill_switch(session: Session, profile_id: str, enabled: bool) -> SafetyRead:
    get_profile_or_404(session, profile_id)
    settings = session.get(ProfileSettings, profile_id)
    if settings is None:
        raise HTTPException(status_code=500, detail="Configuração do perfil ausente")
    if settings.kill_switch_enabled != enabled:
        previous = settings.kill_switch_enabled
        settings.kill_switch_enabled = enabled
        settings.updated_at = datetime.now(UTC)
        session.add(settings)
        session.add(
            AuditLog(
                profile_id=profile_id,
                event_type="kill_switch_alterado",
                payload={"before": previous, "after": enabled},
            )
        )
        session.commit()
    return safety_summary(session, profile_id)


def set_daily_limit(session: Session, profile_id: str, limit: int) -> SafetyRead:
    get_profile_or_404(session, profile_id)
    settings = session.get(ProfileSettings, profile_id)
    if settings is None:
        raise HTTPException(status_code=500, detail="Configuração do perfil ausente")
    if settings.daily_submission_limit != limit:
        previous = settings.daily_submission_limit
        settings.daily_submission_limit = limit
        settings.updated_at = datetime.now(UTC)
        session.add(settings)
        session.add(
            AuditLog(
                profile_id=profile_id,
                event_type="teto_diario_alterado",
                payload={"before": previous, "after": limit},
            )
        )
        session.commit()
    return safety_summary(session, profile_id)


def submission_is_allowed(session: Session, profile_id: str, now: datetime | None = None) -> tuple[bool, str | None]:
    profile = get_profile_or_404(session, profile_id)
    if profile.status != ProfileStatus.ACTIVE:
        return False, "perfil_rascunho"
    summary = safety_summary(session, profile_id, now)
    if summary.kill_switch_enabled:
        return False, "kill_switch_ativo"
    if summary.automatic_submissions_today >= summary.daily_submission_limit:
        return False, "teto_diario_atingido"
    return True, None


def enqueue_manual_review(
    session: Session, profile_id: str, data: ManualReviewCreate
) -> ManualReviewRead:
    get_profile_or_404(session, profile_id)
    existing = session.exec(
        select(ManualReviewItem).where(
            ManualReviewItem.profile_id == profile_id,
            ManualReviewItem.idempotency_key == data.idempotency_key,
        )
    ).first()
    if existing is not None:
        return ManualReviewRead.model_validate(existing, from_attributes=True)
    item = ManualReviewItem(profile_id=profile_id, **data.model_dump())
    session.add(item)
    session.add(
        AuditLog(
            profile_id=profile_id,
            job_id=item.job_id,
            event_type="fila_manual_criada",
            payload={"reason": item.reason, "item_id": item.id},
        )
    )
    session.commit()
    session.refresh(item)
    return ManualReviewRead.model_validate(item, from_attributes=True)


def list_manual_reviews(session: Session, profile_id: str, reason: str | None = None) -> list[ManualReviewRead]:
    get_profile_or_404(session, profile_id)
    statement = select(ManualReviewItem).where(ManualReviewItem.profile_id == profile_id)
    if reason:
        statement = statement.where(ManualReviewItem.reason == reason)
    items = session.exec(statement.order_by(ManualReviewItem.created_at.desc())).all()
    return [ManualReviewRead.model_validate(item, from_attributes=True) for item in items]


def decide_manual_review(
    session: Session, profile_id: str, item_id: str, approved: bool
) -> ManualReviewRead:
    get_profile_or_404(session, profile_id)
    item = session.get(ManualReviewItem, item_id)
    if item is None or item.profile_id != profile_id:
        raise HTTPException(status_code=404, detail="Item de revisão não encontrado")
    if item.status != ManualReviewStatus.PENDING:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Item já foi decidido")
    item.status = ManualReviewStatus.APPROVED if approved else ManualReviewStatus.REJECTED
    item.decided_at = datetime.now(UTC)
    session.add(item)
    session.add(
        AuditLog(
            profile_id=profile_id,
            job_id=item.job_id,
            event_type="fila_manual_decidida",
            payload={"item_id": item.id, "status": item.status},
        )
    )
    session.commit()
    session.refresh(item)
    return ManualReviewRead.model_validate(item, from_attributes=True)


def daily_digest(session: Session, profile_id: str, now: datetime | None = None) -> DailyDigestRead:
    get_profile_or_404(session, profile_id)
    now = now or datetime.now(UTC)
    start, end = _day_bounds_utc(now)
    logs = session.exec(
        select(AuditLog).where(
            AuditLog.profile_id == profile_id,
            AuditLog.event_type == AUTOMATIC_SUBMISSION_EVENT,
            AuditLog.automatic_submission_succeeded.is_(True),
            AuditLog.occurred_at >= start,
            AuditLog.occurred_at < end,
            AuditLog.occurred_at <= now,
        )
    ).all()
    by_platform: dict[str, int] = {}
    for log in logs:
        platform = str(log.payload.get("platform", "desconhecida"))
        by_platform[platform] = by_platform.get(platform, 0) + 1
    return DailyDigestRead(profile_id=profile_id, automatic_submissions=len(logs), by_platform=by_platform)


def update_source_health(session: Session, platform: str, data: SourceHealthUpdate) -> SourceHealthRead:
    source = session.get(SourceHealth, platform)
    if source is None:
        source = SourceHealth(platform=platform)
    source.active = data.active
    source.disabled_reason = None if data.active else data.reason
    source.updated_at = datetime.now(UTC)
    session.add(source)
    session.commit()
    return SourceHealthRead.model_validate(source, from_attributes=True)


def get_source_health(session: Session, platform: str) -> SourceHealthRead:
    source = session.get(SourceHealth, platform)
    if source is None:
        return SourceHealthRead(platform=platform, active=True, disabled_reason=None)
    return SourceHealthRead.model_validate(source, from_attributes=True)


def register_authentication_challenge(
    session: Session, profile_id: str, data: ChallengeRegister, now: datetime | None = None
) -> ChallengeOutcome:
    now = now or datetime.now(UTC)
    local_date = now.astimezone(SAO_PAULO).date()
    session.rollback()
    session.connection().exec_driver_sql("BEGIN IMMEDIATE")
    get_profile_or_404(session, profile_id)
    challenges = session.exec(
        select(AuthenticationChallenge).where(
            AuthenticationChallenge.profile_id == profile_id,
            AuthenticationChallenge.platform == data.platform,
            AuthenticationChallenge.local_date == local_date,
        )
    ).all()
    ordinal = max((challenge.ordinal for challenge in challenges), default=0) + 1
    session.add(AuthenticationChallenge(profile_id=profile_id, local_date=local_date, ordinal=ordinal, **data.model_dump()))
    disabled = ordinal >= 2
    if disabled:
        config = session.exec(select(ProfilePlatformConfig).where(
            ProfilePlatformConfig.profile_id == profile_id,
            ProfilePlatformConfig.platform == data.platform,
        )).first()
        if config is None:
            config = ProfilePlatformConfig(profile_id=profile_id, platform=data.platform)
        config.submission_enabled = False
        config.automation_blocked_at = now
        config.automation_block_reason = "captcha_repetido"
        session.add(config)
        key = f"challenge:{profile_id}:{data.platform}:{local_date.isoformat()}"
        existing = session.exec(select(ManualReviewItem).where(ManualReviewItem.profile_id == profile_id, ManualReviewItem.idempotency_key == key)).first()
        if existing is None:
            session.add(ManualReviewItem(profile_id=profile_id, reason="captcha_repetido", idempotency_key=key, details={"platform": data.platform, "challenge_count": ordinal}))
            session.add(AuditLog(profile_id=profile_id, event_type="fila_manual_criada", payload={"reason": "captcha_repetido", "platform": data.platform}))
    session.commit()
    return ChallengeOutcome(requires_human_intervention=ordinal == 1, automation_disabled=disabled, challenge_count_today=ordinal)
