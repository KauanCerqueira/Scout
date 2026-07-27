from __future__ import annotations

from datetime import UTC, datetime, timedelta

from fastapi import HTTPException
from sqlmodel import Session, func, select

from .models import Profile, Subscription, SubscriptionStatus, UsageEvent, User
from .schemas import ProfileRead, SubscriptionRead, UsageSummaryRead
from .discovery_service import list_opportunities
from .services import get_profile, list_profiles


def profile_for_user(session: Session, user: User) -> ProfileRead | None:
    profiles = list_profiles(session, user.id)
    return profiles[0] if profiles else None


def profile_id_for_user(session: Session, user: User) -> str:
    profile = session.exec(select(Profile).where(Profile.user_id == user.id)).first()
    if profile is None:
        raise HTTPException(status_code=404, detail="Sua conta ainda não possui um perfil")
    return profile.id


def subscription_for_user(session: Session, user: User) -> SubscriptionRead:
    subscription = session.exec(select(Subscription).where(Subscription.user_id == user.id)).first()
    if subscription is None:
        subscription = Subscription(user_id=user.id)
        session.add(subscription)
        session.commit()
        session.refresh(subscription)
    return SubscriptionRead.model_validate(subscription, from_attributes=True)


def usage_for_user(session: Session, user: User) -> UsageSummaryRead:
    rows = session.exec(
        select(UsageEvent.metric, func.sum(UsageEvent.quantity))
        .where(UsageEvent.user_id == user.id)
        .group_by(UsageEvent.metric)
    ).all()
    return UsageSummaryRead(totals={metric: int(total or 0) for metric, total in rows})


def record_usage(
    session: Session,
    user_id: str,
    profile_id: str | None,
    metric: str,
    idempotency_key: str,
    quantity: int = 1,
) -> None:
    if session.exec(select(UsageEvent).where(UsageEvent.idempotency_key == idempotency_key)).first():
        return
    session.add(
        UsageEvent(
            user_id=user_id,
            profile_id=profile_id,
            metric=metric,
            quantity=quantity,
            idempotency_key=idempotency_key,
        )
    )
    session.commit()


def ensure_discovery_allowed(session: Session, user: User, profile_id: str) -> None:
    subscription = session.exec(select(Subscription).where(Subscription.user_id == user.id)).first()
    if subscription is None:
        subscription_for_user(session, user)
        subscription = session.exec(select(Subscription).where(Subscription.user_id == user.id)).one()
    if subscription.status == SubscriptionStatus.ACTIVE:
        return
    if subscription.status != SubscriptionStatus.TRIAL:
        raise HTTPException(status_code=402, detail="Sua assinatura precisa ser regularizada para iniciar uma nova busca")
    opportunities_found = len(list_opportunities(session, profile_id))
    if opportunities_found >= subscription.trial_opportunity_limit:
        raise HTTPException(
            status_code=402,
            detail="Seu trial já encontrou as primeiras oportunidades. Ative o plano individual para continuar buscando.",
        )


def activate_local_subscription(session: Session, user: User) -> SubscriptionRead:
    subscription = session.exec(select(Subscription).where(Subscription.user_id == user.id)).first()
    if subscription is None:
        subscription = Subscription(user_id=user.id)
    subscription.status = SubscriptionStatus.ACTIVE
    subscription.provider = "local"
    subscription.current_period_end = datetime.now(UTC) + timedelta(days=30)
    subscription.updated_at = datetime.now(UTC)
    session.add(subscription)
    session.commit()
    session.refresh(subscription)
    return SubscriptionRead.model_validate(subscription, from_attributes=True)
