from __future__ import annotations

from sqlmodel import Session, select
from rq import Retry

from ..core.db import engine
from ..core.models import Profile, ProfilePlatformConfig, ProfileStatus
from .discovery import run_public_discovery
from .queue import discovery_queue


def discover_profile_platform(profile_id: str, platform: str) -> list[str]:
    with Session(engine) as session:
        return run_public_discovery(session, profile_id, platform)


def enqueue_daily_discovery() -> int:
    queued = 0
    with Session(engine) as session:
        active_ids = set(session.exec(select(Profile.id).where(Profile.status == ProfileStatus.ACTIVE)).all())
        configs = session.exec(select(ProfilePlatformConfig).where(ProfilePlatformConfig.discovery_enabled.is_(True))).all()
        queue = discovery_queue()
        for config in configs:
            if config.profile_id in active_ids:
                queue.enqueue(discover_profile_platform, config.profile_id, config.platform, retry=Retry(max=3, interval=[10, 30, 90]), job_timeout=900)
                queued += 1
    return queued
