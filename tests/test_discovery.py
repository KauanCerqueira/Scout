from pathlib import Path

import pytest
from fastapi import HTTPException
from sqlmodel import select

from backend.app.core.models import AuditLog, Evaluation, Job, SourceHealth
from backend.app.workers.discovery import PLATFORMS, parse_jobs, run_discovery_from_html, run_public_discovery

from .test_evaluation_materials import _active_profile

FIXTURES = Path(__file__).parent / "fixtures" / "discovery"


@pytest.mark.parametrize("platform", PLATFORMS)
def test_each_discovery_connector_parses_fixture(platform: str) -> None:
    html = (FIXTURES / f"{platform}.html").read_text(encoding="utf-8")
    jobs = parse_jobs(platform, html, "https://jobs.example.test")
    assert len(jobs) == 1
    assert jobs[0].source == platform
    assert jobs[0].url.startswith("https://jobs.example.test/")
    assert jobs[0].title


def test_parser_fails_closed_when_markup_changes() -> None:
    with pytest.raises(ValueError, match="mudanÃ§a de HTML"):
        parse_jobs("gupy", "<html><p>layout desconhecido</p></html>", "https://example.test")


def _session(client):
    override = next(iter(client.app.dependency_overrides.values()))
    generator = override()
    return generator, next(generator)


@pytest.mark.parametrize("platform", PLATFORMS)
def test_each_source_service_deduplicates_job_and_records_health(client, platform: str) -> None:
    profile_id = _active_profile(client)
    html = (FIXTURES / f"{platform}.html").read_text(encoding="utf-8")
    generator, session = _session(client)
    try:
        first = run_discovery_from_html(session, profile_id, platform, html, "https://jobs.example.test")
        second = run_discovery_from_html(session, profile_id, platform, html, "https://jobs.example.test")

        jobs = session.exec(select(Job).where(Job.source == platform)).all()
        health = session.get(SourceHealth, platform)
        assert len(first) == 1
        assert len(second) == 1
        assert first == second
        assert len(jobs) == 1
        assert len(session.exec(select(Evaluation).where(Evaluation.profile_id == profile_id, Evaluation.job_id == jobs[0].id)).all()) == 1
        assert len(session.exec(select(AuditLog).where(AuditLog.profile_id == profile_id, AuditLog.job_id == jobs[0].id, AuditLog.event_type == "vaga_avaliada")).all()) == 1
        assert health is not None
        assert health.active is True
        assert health.consecutive_failures == 0
        assert health.last_success_at is not None
    finally:
        generator.close()


def test_parser_failures_disable_only_the_failing_source(client) -> None:
    profile_id = _active_profile(client)
    generator, session = _session(client)
    try:
        for _ in range(3):
            with pytest.raises(ValueError):
                run_discovery_from_html(session, profile_id, "gupy", "<html>quebrado</html>", "https://example.test")

        gupy = session.get(SourceHealth, "gupy")
        indeed = session.get(SourceHealth, "indeed")
        assert gupy is not None and gupy.active is False
        assert gupy.consecutive_failures == 3
        assert indeed is None
    finally:
        generator.close()


def test_profile_platform_can_disable_discovery_without_affecting_other_sources(client) -> None:
    profile_id = _active_profile(client)
    client.patch(f"/profiles/{profile_id}/platforms/gupy", json={"discovery_enabled": False})
    html = (FIXTURES / "gupy.html").read_text(encoding="utf-8")
    generator, session = _session(client)
    try:
        with pytest.raises(HTTPException) as error:
            run_discovery_from_html(session, profile_id, "gupy", html, "https://jobs.example.test")
        assert error.value.status_code == 409
        assert session.get(SourceHealth, "gupy") is None
    finally:
        generator.close()


def test_browser_failures_are_recorded_by_source(client, monkeypatch) -> None:
    profile_id = _active_profile(client)
    monkeypatch.setattr(
        "backend.app.workers.discovery.fetch_public_jobs",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(RuntimeError("browser timeout fixture")),
    )
    generator, session = _session(client)
    try:
        for _ in range(3):
            with pytest.raises(RuntimeError, match="browser timeout"):
                run_public_discovery(session, profile_id, "indeed")
        health = session.get(SourceHealth, "indeed")
        assert health is not None
        assert health.active is False
        assert health.consecutive_failures == 3
        assert "browser timeout fixture" in (health.disabled_reason or "")
    finally:
        generator.close()


def test_public_discovery_preflight_blocks_browser_access(client, monkeypatch) -> None:
    profile_id = _active_profile(client)
    client.patch(f"/profiles/{profile_id}/platforms/gupy", json={"discovery_enabled": False})
    calls = 0

    def fetch(*_args, **_kwargs):
        nonlocal calls
        calls += 1
        return []

    monkeypatch.setattr("backend.app.workers.discovery.fetch_public_jobs", fetch)
    generator, session = _session(client)
    try:
        with pytest.raises(HTTPException) as error:
            run_public_discovery(session, profile_id, "gupy")
        assert error.value.status_code == 409
        assert calls == 0
    finally:
        generator.close()


def test_changed_job_content_updates_shared_job_and_creates_new_evaluation(client) -> None:
    profile_id = _active_profile(client)
    html = (FIXTURES / "gupy.html").read_text(encoding="utf-8")
    generator, session = _session(client)
    try:
        first = run_discovery_from_html(session, profile_id, "gupy", html, "https://jobs.example.test")
        changed = html.replace("Python", "Python Sênior")
        second = run_discovery_from_html(session, profile_id, "gupy", changed, "https://jobs.example.test")
        reverted = run_discovery_from_html(session, profile_id, "gupy", html, "https://jobs.example.test")
        jobs = session.exec(select(Job).where(Job.source == "gupy")).all()
        evaluations = session.exec(select(Evaluation).where(Evaluation.profile_id == profile_id, Evaluation.job_id == jobs[0].id)).all()
        assert first != second
        assert reverted == first
        assert len(jobs) == 1
        assert len(evaluations) == 2
        assert "Sênior" not in jobs[0].title
        assert evaluations[0].job_content_hash != evaluations[1].job_content_hash
        assert client.post(f"/profiles/{profile_id}/evaluations/{second[0]}/materials", json={}).status_code == 409
    finally:
        generator.close()
