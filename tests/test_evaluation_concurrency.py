from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from threading import Barrier

from sqlalchemy import event
from sqlalchemy.pool import NullPool
from sqlmodel import SQLModel, Session, create_engine, select

from backend.app.core.evaluation_service import evaluate_job
from backend.app.core.models import AuditLog, Evaluation, Profile, ProfileSettings, ProfileStatus, ProfileVersion
from backend.app.core.schemas import EvaluationCreate, JobCreate


def test_concurrent_identical_evaluations_share_one_snapshot(tmp_path) -> None:
    engine = create_engine(
        f"sqlite:///{(tmp_path / 'evaluation-concurrency.db').as_posix()}",
        connect_args={"check_same_thread": False, "timeout": 5},
        poolclass=NullPool,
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
    with Session(engine) as session:
        profile = Profile(status=ProfileStatus.ACTIVE)
        session.add(profile)
        session.commit()
        version = ProfileVersion(
            profile_id=profile.id,
            number=1,
            label="Concorrência",
            profession="Desenvolvimento",
            target_roles=["Python"],
            work_models=["remoto"],
            confirmed_at=datetime.now(UTC),
        )
        session.add_all([version, ProfileSettings(profile_id=profile.id)])
        session.commit()
        profile.current_version_id = version.id
        session.add(profile)
        session.commit()
        profile_id = profile.id

    barrier = Barrier(2)
    data = EvaluationCreate(
        job=JobCreate(
            source="gupy",
            url="https://example.test/concurrent-evaluation",
            title="Python",
            description="Python APIs remoto",
        )
    )

    def evaluate() -> str:
        with Session(engine) as session:
            session.connection()
            barrier.wait(timeout=5)
            return evaluate_job(session, profile_id, data).id

    try:
        with ThreadPoolExecutor(max_workers=2) as pool:
            ids = [future.result(timeout=10) for future in [pool.submit(evaluate), pool.submit(evaluate)]]
        assert len(set(ids)) == 1
        with Session(engine) as session:
            assert len(session.exec(select(Evaluation)).all()) == 1
            assert len(session.exec(select(AuditLog).where(AuditLog.event_type == "vaga_avaliada")).all()) == 1
    finally:
        engine.dispose()
