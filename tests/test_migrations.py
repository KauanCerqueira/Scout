from __future__ import annotations

import os
from pathlib import Path
import sqlite3
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]
REVISIONS = [
    "0001_initial_schema",
    "0002_onboarding_sessions",
    "0003_scoring_materials",
    "0004_discovery_health",
    "0005_submission_state_machine",
    "0006_align_legacy_schema",
    "0007_unique_evaluation_snapshots",
    "0008_discovery_runs",
    "0009_job_company",
    "0010_user_owned_saas",
]


def _alembic(database: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    environment = {**os.environ, "SCOUT_DATABASE_URL": f"sqlite:///{database.as_posix()}"}
    return subprocess.run(
        [sys.executable, "-m", "alembic", *arguments],
        cwd=ROOT,
        env=environment,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )


def _assert_ok(result: subprocess.CompletedProcess[str]) -> None:
    assert result.returncode == 0, f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"


def test_fresh_database_reaches_head_is_idempotent_and_has_no_drift(tmp_path) -> None:
    database = tmp_path / "fresh.db"
    _assert_ok(_alembic(database, "upgrade", "head"))
    _assert_ok(_alembic(database, "upgrade", "head"))
    current = _alembic(database, "current")
    _assert_ok(current)
    assert "0010_user_owned_saas (head)" in current.stdout
    _assert_ok(_alembic(database, "check"))


@pytest.mark.parametrize("revision", REVISIONS)
def test_every_existing_revision_can_upgrade_to_head_without_drift(tmp_path, revision: str) -> None:
    database = tmp_path / f"{revision}.db"
    _assert_ok(_alembic(database, "upgrade", revision))
    _assert_ok(_alembic(database, "upgrade", "head"))
    current = _alembic(database, "current")
    _assert_ok(current)
    assert "0010_user_owned_saas (head)" in current.stdout
    _assert_ok(_alembic(database, "check"))


def test_legacy_application_is_backfilled_when_upgrading_submission_state_machine(tmp_path) -> None:
    database = tmp_path / "legacy-application.db"
    _assert_ok(_alembic(database, "upgrade", "0004_discovery_health"))
    timestamp = "2026-07-22 12:00:00"
    with sqlite3.connect(database) as connection:
        connection.execute(
            "INSERT INTO profiles (id, status, current_version_id, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
            ("profile-1", "ativo", "version-1", timestamp, timestamp),
        )
        connection.execute(
            """INSERT INTO profile_versions
               (id, profile_id, number, label, profession, target_roles, locations,
                work_models, known_gaps, attributes, confirmed_at, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            ("version-1", "profile-1", 1, "Pessoa", "Dev", "[]", "[]", "[]", "[]", "{}", timestamp, timestamp),
        )
        connection.execute(
            """INSERT INTO jobs
               (id, source, url, title, created_at, salary_currency, description, content_hash)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            ("job-1", "gupy", "https://example.test/job/1", "Dev", timestamp, "BRL", "Dev", "hash-1"),
        )
        connection.execute(
            """INSERT INTO applications
               (id, profile_id, profile_version_id, job_id, status, created_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            ("application-1", "profile-1", "version-1", "job-1", "pronta", timestamp),
        )
        connection.commit()

    _assert_ok(_alembic(database, "upgrade", "head"))
    with sqlite3.connect(database) as connection:
        application = connection.execute(
            "SELECT evaluation_id, platform, attempt_count FROM applications WHERE id = ?",
            ("application-1",),
        ).fetchone()
        assert application is not None
        evaluation_id, platform, attempt_count = application
        assert evaluation_id
        assert platform == "gupy"
        assert attempt_count == 0
        evaluation = connection.execute(
            "SELECT decision, reason, job_content_hash FROM evaluations WHERE id = ?",
            (evaluation_id,),
        ).fetchone()
        assert evaluation == ("revisao_manual", "migracao_legada", "hash-1")


def test_duplicate_evaluation_snapshots_are_consolidated_with_traceability(tmp_path) -> None:
    database = tmp_path / "duplicate-evaluations.db"
    _assert_ok(_alembic(database, "upgrade", "0006_align_legacy_schema"))
    timestamp = "2026-07-22 12:00:00"
    with sqlite3.connect(database) as connection:
        connection.execute(
            "INSERT INTO profiles (id, status, current_version_id, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
            ("profile-1", "ativo", "version-1", timestamp, timestamp),
        )
        connection.execute(
            """INSERT INTO profile_versions
               (id, profile_id, number, label, profession, target_roles, locations,
                work_models, known_gaps, attributes, confirmed_at, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            ("version-1", "profile-1", 1, "Pessoa", "Dev", "[]", "[]", "[]", "[]", "{}", timestamp, timestamp),
        )
        connection.execute(
            """INSERT INTO jobs
               (id, source, url, title, created_at, salary_currency, description, content_hash)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            ("job-1", "gupy", "https://example.test/job/duplicate", "Dev", timestamp, "BRL", "Dev", "hash-1"),
        )
        for evaluation_id, created_at in (("evaluation-1", timestamp), ("evaluation-2", "2026-07-22 12:01:00")):
            connection.execute(
                """INSERT INTO evaluations
                   (id, profile_id, profile_version_id, job_id, score, decision, created_at,
                    breakdown, scorer_version, job_content_hash)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (evaluation_id, "profile-1", "version-1", "job-1", 80, "automatico", created_at, "{}", "1", "hash-1"),
            )
        connection.execute(
            """INSERT INTO generated_resumes
               (id, evaluation_id, profile_id, profile_version_id, job_id, storage_key,
                sha256, byte_size, generator_version, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            ("resume-1", "evaluation-2", "profile-1", "version-1", "job-1", "legacy.docx", "0" * 64, 1, "1", timestamp),
        )
        connection.execute(
            """INSERT INTO screening_answer_drafts
               (id, evaluation_id, profile_id, profile_version_id, job_id, question,
                answer, answer_hash, generator_version, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            ("answer-1", "evaluation-2", "profile-1", "version-1", "job-1", "Q", "A", "1" * 64, "1", timestamp),
        )
        connection.execute(
            """INSERT INTO applications
               (id, profile_id, profile_version_id, job_id, status, created_at,
                resume_id, evaluation_id, platform)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            ("application-1", "profile-1", "version-1", "job-1", "pronta", timestamp, "resume-1", "evaluation-2", "gupy"),
        )
        connection.execute(
            """INSERT INTO manual_review_items
               (id, profile_id, job_id, reason, status, idempotency_key, details, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            ("review-1", "profile-1", "job-1", "score_baixo_mas_relevante", "pendente", "evaluation:evaluation-2", '{"evaluation_id":"evaluation-2"}', timestamp),
        )
        connection.execute(
            """INSERT INTO audit_logs
               (id, profile_id, profile_version_id, job_id, event_type,
                automatic_submission_succeeded, payload, occurred_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            ("audit-1", "profile-1", "version-1", "job-1", "vaga_avaliada", 0, '{"evaluation_id":"evaluation-2"}', timestamp),
        )
        connection.commit()

    _assert_ok(_alembic(database, "upgrade", "head"))
    with sqlite3.connect(database) as connection:
        assert connection.execute("SELECT id FROM evaluations").fetchall() == [("evaluation-1",)]
        assert connection.execute("SELECT alias_id, evaluation_id FROM evaluation_aliases").fetchall() == [("evaluation-2", "evaluation-1")]
        for table in ("generated_resumes", "screening_answer_drafts", "applications"):
            assert connection.execute(f"SELECT evaluation_id FROM {table}").fetchone() == ("evaluation-1",)
        assert connection.execute("SELECT json_extract(details, '$.evaluation_id') FROM manual_review_items").fetchone() == ("evaluation-1",)
        assert connection.execute("SELECT json_extract(payload, '$.evaluation_id') FROM audit_logs").fetchone() == ("evaluation-2",)
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []
