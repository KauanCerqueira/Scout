from __future__ import annotations

from datetime import UTC, datetime

from fastapi import HTTPException
from sqlmodel import Session, select

from .models import (
    Application,
    DiscoveryRun,
    DiscoveryRunStatus,
    Evaluation,
    GeneratedResume,
    Job,
    ProfilePlatformConfig,
    ProfileStatus,
)
from .job_quality import looks_like_real_job
from .schemas import ApplicationSummaryRead, OpportunityRead
from .services import get_profile_or_404


ACTIVE_RUN_STATUSES = (DiscoveryRunStatus.QUEUED, DiscoveryRunStatus.RUNNING)


def create_discovery_run(session: Session, profile_id: str) -> tuple[DiscoveryRun, bool]:
    profile = get_profile_or_404(session, profile_id)
    if profile.status != ProfileStatus.ACTIVE:
        raise HTTPException(status_code=409, detail="Ative o perfil antes de buscar oportunidades")

    active = session.exec(
        select(DiscoveryRun)
        .where(DiscoveryRun.profile_id == profile_id, DiscoveryRun.status.in_(ACTIVE_RUN_STATUSES))
        .order_by(DiscoveryRun.created_at.desc())
    ).first()
    if active is not None:
        return active, False

    configs = session.exec(
        select(ProfilePlatformConfig)
        .where(
            ProfilePlatformConfig.profile_id == profile_id,
            ProfilePlatformConfig.discovery_enabled.is_(True),
        )
        .order_by(ProfilePlatformConfig.platform)
    ).all()
    platforms = [config.platform for config in configs]
    if not platforms:
        raise HTTPException(
            status_code=409,
            detail="Habilite ao menos uma fonte em Configurações antes de buscar",
        )

    run = DiscoveryRun(profile_id=profile_id, platforms=platforms)
    session.add(run)
    session.commit()
    session.refresh(run)
    return run, True


def latest_discovery_run(session: Session, profile_id: str) -> DiscoveryRun | None:
    get_profile_or_404(session, profile_id)
    return session.exec(
        select(DiscoveryRun)
        .where(DiscoveryRun.profile_id == profile_id)
        .order_by(DiscoveryRun.created_at.desc())
    ).first()


def get_discovery_run(session: Session, profile_id: str, run_id: str) -> DiscoveryRun:
    get_profile_or_404(session, profile_id)
    run = session.get(DiscoveryRun, run_id)
    if run is None or run.profile_id != profile_id:
        raise HTTPException(status_code=404, detail="Rodada de busca não encontrada")
    return run


def mark_discovery_run_failed(session: Session, run: DiscoveryRun, message: str) -> DiscoveryRun:
    run.status = DiscoveryRunStatus.FAILED
    run.failed_platforms = {"fila": message[:300]}
    run.finished_at = datetime.now(UTC)
    session.add(run)
    session.commit()
    session.refresh(run)
    return run


def list_opportunities(
    session: Session,
    profile_id: str,
    *,
    include_manual: bool = False,
    limit: int = 100,
) -> list[OpportunityRead]:
    get_profile_or_404(session, profile_id)
    evaluations = session.exec(
        select(Evaluation)
        .where(Evaluation.profile_id == profile_id)
        .order_by(Evaluation.created_at.desc())
        .limit(min(max(limit * 3, limit), 500))
    ).all()

    latest_by_job: list[Evaluation] = []
    seen_jobs: set[str] = set()
    for evaluation in evaluations:
        if evaluation.job_id in seen_jobs:
            continue
        job = session.get(Job, evaluation.job_id)
        if (
            job is None
            or (not include_manual and job.source == "linkedin_manual")
            or (job.source != "linkedin_manual" and not looks_like_real_job(job.title, job.url))
        ):
            continue
        seen_jobs.add(evaluation.job_id)
        latest_by_job.append(evaluation)
        if len(latest_by_job) >= limit:
            break

    result: list[OpportunityRead] = []
    for evaluation in latest_by_job:
        job = session.get(Job, evaluation.job_id)
        if job is None:
            continue
        has_materials = session.exec(
            select(GeneratedResume.id).where(
                GeneratedResume.profile_id == profile_id,
                GeneratedResume.evaluation_id == evaluation.id,
            )
        ).first() is not None
        application = session.exec(
            select(Application).where(
                Application.profile_id == profile_id,
                Application.job_id == job.id,
            )
        ).first()
        result.append(
            OpportunityRead(
                evaluation_id=evaluation.id,
                job_id=job.id,
                source=job.source,
                url=job.url,
                title=job.title,
                company=job.company,
                location=job.location,
                work_model=job.work_model,
                salary_min_brl=job.salary_min_brl,
                salary_max_brl=job.salary_max_brl,
                score=evaluation.score,
                decision=evaluation.decision,
                reason=evaluation.reason,
                breakdown=evaluation.breakdown,
                evaluated_at=evaluation.created_at,
                has_materials=has_materials,
                application_status=str(application.status) if application else None,
            )
        )
    return result


def get_opportunity(session: Session, profile_id: str, evaluation_id: str) -> OpportunityRead:
    opportunities = list_opportunities(session, profile_id, include_manual=True, limit=500)
    opportunity = next(
        (item for item in opportunities if item.evaluation_id == evaluation_id),
        None,
    )
    if opportunity is None:
        raise HTTPException(status_code=404, detail="Oportunidade não encontrada")
    return opportunity


def list_applications(session: Session, profile_id: str) -> list[ApplicationSummaryRead]:
    get_profile_or_404(session, profile_id)
    applications = session.exec(
        select(Application)
        .where(Application.profile_id == profile_id)
        .order_by(Application.updated_at.desc())
    ).all()
    result: list[ApplicationSummaryRead] = []
    for application in applications:
        job = session.get(Job, application.job_id)
        evaluation = session.get(Evaluation, application.evaluation_id)
        if job is None or evaluation is None:
            continue
        result.append(
            ApplicationSummaryRead(
                id=application.id,
                profile_id=application.profile_id,
                profile_version_id=application.profile_version_id,
                job_id=application.job_id,
                evaluation_id=application.evaluation_id,
                platform=application.platform,
                resume_id=application.resume_id,
                status=str(application.status),
                attempt_count=application.attempt_count,
                external_reference=application.external_reference,
                last_error_code=application.last_error_code,
                title=job.title,
                company=job.company,
                source=job.source,
                url=job.url,
                score=evaluation.score,
                created_at=application.created_at,
                updated_at=application.updated_at,
            )
        )
    return result
