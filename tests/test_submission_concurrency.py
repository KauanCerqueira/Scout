from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from threading import Barrier, Event, Lock

from sqlalchemy import event
from sqlalchemy.pool import NullPool
from sqlmodel import SQLModel, Session, create_engine, select

from backend.app.core.models import (
    Application,
    ApplicationMode,
    ApplicationStatus,
    AuditLog,
    Evaluation,
    GeneratedResume,
    Job,
    ManualReviewItem,
    ManualReviewReason,
    Profile,
    ProfilePlatformConfig,
    ProfileSettings,
    ProfileStatus,
    ProfileVersion,
    SourceHealth,
    SubmissionAttempt,
)
from backend.app.core.safety import AUTOMATIC_SUBMISSION_EVENT
from backend.app.core.submission import SubmissionResult, claim_submission, execute_submission


class _Credentials:
    def available(self, profile_id: str, platform: str) -> bool:
        return True


def _engine(tmp_path):
    database_path = (tmp_path / "submission-concurrency.db").as_posix()
    engine = create_engine(
        f"sqlite:///{database_path}",
        connect_args={"check_same_thread": False, "timeout": 5},
        poolclass=NullPool,
        pool_pre_ping=True,
    )

    @event.listens_for(engine, "connect")
    def configure_sqlite(connection, _record) -> None:
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA busy_timeout=5000")
        cursor.close()

    with engine.connect() as connection:
        connection.exec_driver_sql("PRAGMA journal_mode=WAL")
    SQLModel.metadata.create_all(engine)
    return engine


def _seed_applications(engine, count: int = 2, daily_limit: int = 1) -> tuple[str, list[str]]:
    with Session(engine) as session:
        profile = Profile(status=ProfileStatus.ACTIVE)
        session.add(profile)
        session.commit()
        session.refresh(profile)

        version = ProfileVersion(
            profile_id=profile.id,
            number=1,
            label="Concorrência",
            profession="Desenvolvimento",
            target_roles=["Python"],
            locations=["Brasil"],
            work_models=["remoto"],
            confirmed_at=datetime.now(UTC),
        )
        session.add_all(
            [
                version,
                ProfileSettings(
                    profile_id=profile.id,
                    application_mode=ApplicationMode.AUTOMATIC,
                    daily_submission_limit=daily_limit,
                ),
                ProfilePlatformConfig(
                    profile_id=profile.id,
                    platform="gupy",
                    submission_enabled=True,
                    account_configured=True,
                ),
                SourceHealth(platform="gupy", active=True),
            ]
        )
        session.commit()
        profile.current_version_id = version.id
        session.add(profile)
        session.commit()

        application_ids: list[str] = []
        for index in range(count):
            job = Job(
                source="gupy",
                url=f"https://example.test/concurrency/{index}",
                title="Desenvolvedor Python",
                description="Python remoto",
            )
            session.add(job)
            session.commit()
            evaluation = Evaluation(
                profile_id=profile.id,
                profile_version_id=version.id,
                job_id=job.id,
                score=90,
                decision="automatico",
            )
            session.add(evaluation)
            session.commit()
            resume = GeneratedResume(
                evaluation_id=evaluation.id,
                profile_id=profile.id,
                profile_version_id=version.id,
                job_id=job.id,
                storage_key=f"concurrency-{index}.docx",
                sha256="0" * 64,
                byte_size=1,
            )
            session.add(resume)
            session.commit()
            application = Application(
                profile_id=profile.id,
                profile_version_id=version.id,
                job_id=job.id,
                evaluation_id=evaluation.id,
                platform="gupy",
                resume_id=resume.id,
            )
            session.add(application)
            session.commit()
            application_ids.append(application.id)
        return profile.id, application_ids


def test_concurrent_claims_cannot_exceed_daily_limit(tmp_path) -> None:
    engine = _engine(tmp_path)
    profile_id, application_ids = _seed_applications(engine)
    barrier = Barrier(2)
    fixed_now = datetime.now(UTC)

    def claim(application_id: str) -> ApplicationStatus:
        with Session(engine) as session:
            session.connection()
            barrier.wait(timeout=5)
            return claim_submission(session, application_id, _Credentials(), now=fixed_now).application.status

    try:
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(claim, application_id) for application_id in application_ids]
            statuses = [future.result(timeout=10) for future in futures]

        assert sorted(statuses) == sorted(
            [ApplicationStatus.RESERVED.value, ApplicationStatus.MANUAL_REVIEW.value]
        )
        with Session(engine) as session:
            applications = session.exec(select(Application).where(Application.id.in_(application_ids))).all()
            attempts = session.exec(select(SubmissionAttempt)).all()
            reviews = session.exec(
                select(ManualReviewItem).where(ManualReviewItem.profile_id == profile_id)
            ).all()

            assert sum(app.status == ApplicationStatus.RESERVED for app in applications) == 1
            assert sum(app.status == ApplicationStatus.MANUAL_REVIEW for app in applications) == 1
            assert sum(app.submission_date_local is not None for app in applications) == 1
            assert sum(app.attempt_count for app in applications) == 1
            assert len(attempts) == 1
            assert [review.reason for review in reviews] == [ManualReviewReason.DAILY_LIMIT_REACHED]
    finally:
        engine.dispose()


def test_only_one_concurrent_worker_acquires_the_same_application(tmp_path) -> None:
    engine = _engine(tmp_path)
    _, application_ids = _seed_applications(engine, count=1, daily_limit=2)
    application_id = application_ids[0]
    barrier = Barrier(2)
    fixed_now = datetime.now(UTC)

    def claim() -> tuple[bool, str | None]:
        with Session(engine) as session:
            session.connection()
            barrier.wait(timeout=5)
            outcome = claim_submission(session, application_id, _Credentials(), now=fixed_now)
            return outcome.acquired, outcome.application.lease_token

    try:
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(claim) for _ in range(2)]
            outcomes = [future.result(timeout=10) for future in futures]

        assert sorted(acquired for acquired, _token in outcomes) == [False, True]
        assert len({token for _acquired, token in outcomes}) == 1
        with Session(engine) as session:
            application = session.get(Application, application_id)
            attempts = session.exec(
                select(SubmissionAttempt).where(SubmissionAttempt.application_id == application_id)
            ).all()
            assert application is not None
            assert application.status == ApplicationStatus.RESERVED
            assert application.attempt_count == 1
            assert len(attempts) == 1
    finally:
        engine.dispose()


def test_duplicate_worker_does_not_repeat_external_effect(tmp_path) -> None:
    engine = _engine(tmp_path)
    _, application_ids = _seed_applications(engine, count=1, daily_limit=2)
    application_id = application_ids[0]

    class BlockingSubmitter:
        def __init__(self) -> None:
            self.entered = Event()
            self.release = Event()
            self.lock = Lock()
            self.calls = 0

        def submit(self, _application_id: str) -> SubmissionResult:
            with self.lock:
                self.calls += 1
            self.entered.set()
            assert self.release.wait(timeout=5)
            return SubmissionResult("submitted", reference="receipt-concorrente")

    submitter = BlockingSubmitter()

    def execute() -> ApplicationStatus:
        with Session(engine) as session:
            return execute_submission(session, application_id, submitter, _Credentials()).status

    try:
        with ThreadPoolExecutor(max_workers=2) as pool:
            first = pool.submit(execute)
            assert submitter.entered.wait(timeout=5)
            second = pool.submit(execute)
            try:
                assert second.result(timeout=5) == ApplicationStatus.SUBMITTING
            finally:
                submitter.release.set()
            assert first.result(timeout=5) == ApplicationStatus.SUBMITTED

        with Session(engine) as session:
            application = session.get(Application, application_id)
            attempts = session.exec(
                select(SubmissionAttempt).where(SubmissionAttempt.application_id == application_id)
            ).all()
            logs = session.exec(
                select(AuditLog).where(AuditLog.event_type == AUTOMATIC_SUBMISSION_EVENT)
            ).all()
            assert application is not None
            assert application.status == ApplicationStatus.SUBMITTED
            assert submitter.calls == 1
            assert len(attempts) == 1
            assert len([log for log in logs if log.payload.get("application_id") == application_id]) == 1
    finally:
        submitter.release.set()
        engine.dispose()
