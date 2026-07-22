from datetime import UTC, datetime

from backend.app.core.models import AuditLog, ManualReviewReason
from backend.app.core.safety import automatic_submissions_today

from .test_profiles import create_draft


def test_kill_switch_is_idempotent_and_isolated(client) -> None:
    profile_a = create_draft(client, "Perfil A")
    profile_b = create_draft(client, "Perfil B")

    first = client.put(f"/profiles/{profile_a['id']}/safety/kill-switch", json={"enabled": True})
    repeated = client.put(f"/profiles/{profile_a['id']}/safety/kill-switch", json={"enabled": True})

    assert first.status_code == repeated.status_code == 200
    assert client.get(f"/profiles/{profile_b['id']}/safety").json()["kill_switch_enabled"] is False
    logs = client.get(f"/profiles/{profile_a['id']}/audit-logs").json()
    assert [log["event_type"] for log in logs].count("kill_switch_alterado") == 1


def test_manual_review_is_idempotent_and_cannot_cross_profiles(client) -> None:
    profile_a = create_draft(client, "Perfil A")
    profile_b = create_draft(client, "Perfil B")
    payload = {
        "reason": "teto_diario_atingido",
        "idempotency_key": "profile-a-job-1-daily-limit",
    }

    first = client.post(f"/profiles/{profile_a['id']}/manual-review", json=payload)
    repeated = client.post(f"/profiles/{profile_a['id']}/manual-review", json=payload)
    assert first.status_code == 201
    assert repeated.status_code == 201
    assert first.json()["id"] == repeated.json()["id"]
    assert len(client.get(f"/profiles/{profile_a['id']}/manual-review").json()) == 1

    cross_profile = client.post(
        f"/profiles/{profile_b['id']}/manual-review/{first.json()['id']}/approve"
    )
    assert cross_profile.status_code == 404
    approved = client.post(f"/profiles/{profile_a['id']}/manual-review/{first.json()['id']}/approve")
    assert approved.status_code == 200
    assert approved.json()["status"] == "aprovado"
    assert client.post(f"/profiles/{profile_a['id']}/manual-review/{first.json()['id']}/reject").status_code == 409


def test_daily_count_uses_successful_automatic_events_in_sao_paulo(client) -> None:
    profile = create_draft(client, "Perfil A")
    session_override = next(iter(client.app.dependency_overrides.values()))
    session_generator = session_override()
    session = next(session_generator)
    try:
        session.add_all(
            [
                AuditLog(
                    profile_id=profile["id"],
                    event_type="candidatura_automatica_enviada",
                    automatic_submission_succeeded=True,
                    occurred_at=datetime(2026, 7, 22, 2, 30, tzinfo=UTC),
                ),
                AuditLog(
                    profile_id=profile["id"],
                    event_type="candidatura_automatica_enviada",
                    automatic_submission_succeeded=True,
                    occurred_at=datetime(2026, 7, 22, 15, 0, tzinfo=UTC),
                ),
                AuditLog(
                    profile_id=profile["id"],
                    event_type="candidatura_automatica_enviada",
                    automatic_submission_succeeded=False,
                    occurred_at=datetime(2026, 7, 22, 16, 0, tzinfo=UTC),
                ),
            ]
        )
        session.commit()
        assert automatic_submissions_today(
            session, profile["id"], datetime(2026, 7, 22, 3, tzinfo=UTC)
        ) == 0
        assert automatic_submissions_today(
            session, profile["id"], datetime(2026, 7, 23, 2, tzinfo=UTC)
        ) == 1
    finally:
        session_generator.close()


def test_second_challenge_blocks_only_profile_platform_and_queues_review(client) -> None:
    profile_a = create_draft(client, "Perfil A")
    profile_b = create_draft(client, "Perfil B")
    payload = {"platform": "gupy", "challenge_type": "captcha"}

    first = client.post(f"/profiles/{profile_a['id']}/authentication-challenges", json=payload)
    second = client.post(f"/profiles/{profile_a['id']}/authentication-challenges", json=payload)

    assert first.json() == {
        "requires_human_intervention": True,
        "automation_disabled": False,
        "challenge_count_today": 1,
    }
    assert second.json()["automation_disabled"] is True
    assert len(client.get(f"/profiles/{profile_a['id']}/manual-review").json()) == 1
    assert client.get(f"/profiles/{profile_b['id']}/manual-review").json() == []


def test_source_health_is_global(client) -> None:
    source = client.put("/sources/gupy/health", json={"active": False, "reason": "parser_quebrado"})
    assert source.status_code == 200
    assert source.json() == {"platform": "gupy", "active": False, "disabled_reason": "parser_quebrado"}
    assert client.get("/sources/gupy/health").json()["active"] is False
