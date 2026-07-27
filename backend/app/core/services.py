from __future__ import annotations

from datetime import UTC, datetime

from fastapi import HTTPException, status
from sqlmodel import Session, select

from .models import AuditLog, Profile, ProfileSettings, ProfileStatus, ProfileVersion
from .schemas import (
    ProfileDraftCreate,
    ProfileRead,
    ProfileVersionRead,
    ProfileSettingsRead,
    ProfileSettingsUpdate,
    ProfileVersionCreate,
)


def _profile_read(profile: Profile, version: ProfileVersion) -> ProfileRead:
    return ProfileRead(
        id=profile.id,
        status=profile.status,
        current_version_id=profile.current_version_id,
        label=version.label,
        profession=version.profession,
        version_number=version.number,
    )


def get_profile_or_404(session: Session, profile_id: str) -> Profile:
    profile = session.get(Profile, profile_id)
    if profile is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Perfil não encontrado")
    return profile


def get_current_version_or_404(session: Session, profile: Profile) -> ProfileVersion:
    if profile.current_version_id is None:
        raise HTTPException(status_code=500, detail="Perfil sem versão atual")
    version = session.get(ProfileVersion, profile.current_version_id)
    if version is None:
        raise HTTPException(status_code=500, detail="Versão atual não encontrada")
    return version


def create_draft(session: Session, data: ProfileDraftCreate, user_id: str | None = None) -> ProfileRead:
    profile = Profile(user_id=user_id)
    version = ProfileVersion(profile_id=profile.id, number=1, **data.model_dump())
    profile.current_version_id = version.id
    settings = ProfileSettings(profile_id=profile.id)
    session.add(profile)
    session.add(version)
    session.add(settings)
    session.commit()
    session.refresh(profile)
    return _profile_read(profile, version)


def list_profiles(session: Session, user_id: str | None = None) -> list[ProfileRead]:
    statement = select(Profile)
    if user_id is not None:
        statement = statement.where(Profile.user_id == user_id)
    profiles = session.exec(statement.order_by(Profile.created_at.desc())).all()
    result: list[ProfileRead] = []
    for profile in profiles:
        result.append(_profile_read(profile, get_current_version_or_404(session, profile)))
    return result


def get_profile(session: Session, profile_id: str) -> ProfileRead:
    profile = get_profile_or_404(session, profile_id)
    return _profile_read(profile, get_current_version_or_404(session, profile))


def list_profile_versions(session: Session, profile_id: str) -> list[ProfileVersionRead]:
    get_profile_or_404(session, profile_id)
    versions = session.exec(
        select(ProfileVersion)
        .where(ProfileVersion.profile_id == profile_id)
        .order_by(ProfileVersion.number.desc())
    ).all()
    return [ProfileVersionRead.model_validate(version) for version in versions]


def create_profile_version(
    session: Session, profile_id: str, data: ProfileVersionCreate
) -> ProfileRead:
    profile = get_profile_or_404(session, profile_id)
    current = get_current_version_or_404(session, profile)
    version = ProfileVersion(
        profile_id=profile.id,
        number=current.number + 1,
        confirmed_at=datetime.now(UTC) if profile.status == ProfileStatus.ACTIVE else None,
        **data.model_dump(),
    )
    session.add(version)
    session.flush()
    profile.current_version_id = version.id
    profile.updated_at = datetime.now(UTC)
    session.add(profile)
    session.add(
        AuditLog(
            profile_id=profile.id,
            profile_version_id=version.id,
            event_type="perfil_versionado",
            payload={"previous_version_id": current.id, "version_number": version.number},
        )
    )
    session.commit()
    session.refresh(profile)
    return _profile_read(profile, version)


def get_settings(session: Session, profile_id: str) -> ProfileSettingsRead:
    get_profile_or_404(session, profile_id)
    settings = session.get(ProfileSettings, profile_id)
    if settings is None:
        raise HTTPException(status_code=500, detail="Configuração do perfil ausente")
    return ProfileSettingsRead.model_validate(settings)


def update_settings(
    session: Session, profile_id: str, data: ProfileSettingsUpdate
) -> ProfileSettingsRead:
    get_profile_or_404(session, profile_id)
    settings = session.get(ProfileSettings, profile_id)
    if settings is None:
        raise HTTPException(status_code=500, detail="Configuração do perfil ausente")
    before = {
        "application_mode": settings.application_mode,
        "score_threshold": settings.score_threshold,
        "daily_submission_limit": settings.daily_submission_limit,
        "kill_switch_enabled": settings.kill_switch_enabled,
    }
    changes = data.model_dump(exclude_none=True)
    for field, value in changes.items():
        setattr(settings, field, value)
    settings.updated_at = datetime.now(UTC)
    if changes:
        session.add(
            AuditLog(
                profile_id=profile_id,
                event_type="configuracao_perfil_alterada",
                payload={"before": before, "after": {**before, **changes}},
            )
        )
    session.add(settings)
    session.commit()
    session.refresh(settings)
    return ProfileSettingsRead.model_validate(settings)
