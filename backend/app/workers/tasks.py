from __future__ import annotations

from sqlmodel import Session, select
from rq import Retry

from ..core.db import engine
from datetime import UTC, datetime

from ..core.models import DiscoveryRun, DiscoveryRunStatus, Profile, ProfilePlatformConfig, ProfileStatus
from .discovery import run_public_discovery
from .queue import discovery_queue


def discover_profile_platform(profile_id: str, platform: str) -> list[str]:
    with Session(engine) as session:
        return run_public_discovery(session, profile_id, platform)


def discover_profile_run(run_id: str) -> list[str]:
    with Session(engine) as session:
        run = session.get(DiscoveryRun, run_id)
        if run is None:
            return []
        run.status = DiscoveryRunStatus.RUNNING
        run.started_at = datetime.now(UTC)
        session.add(run)
        session.commit()

        evaluation_ids: list[str] = []
        completed: list[str] = []
        failed: dict[str, str] = {}
        for platform in run.platforms:
            try:
                evaluation_ids.extend(run_public_discovery(session, run.profile_id, platform))
                completed.append(platform)
            except Exception as exc:
                failed[platform] = str(exc)[:300]
            run.completed_platforms = list(completed)
            run.failed_platforms = dict(failed)
            run.evaluation_ids = list(dict.fromkeys(evaluation_ids))
            session.add(run)
            session.commit()

        run.finished_at = datetime.now(UTC)
        if failed and completed:
            run.status = DiscoveryRunStatus.PARTIAL
        elif failed:
            run.status = DiscoveryRunStatus.FAILED
        else:
            run.status = DiscoveryRunStatus.COMPLETED
        session.add(run)
        session.commit()
        return run.evaluation_ids


def enqueue_profile_discovery(run_id: str) -> str:
    job = discovery_queue().enqueue(
        discover_profile_run,
        run_id,
        retry=Retry(max=1, interval=[30]),
        job_timeout=1200,
    )
    return job.id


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
