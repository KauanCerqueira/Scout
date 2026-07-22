from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from backend.app.core.models import ApplicationStatus
from backend.app.core.submission import SubmissionResult, claim_submission, execute_submission, mark_submitting

from .test_evaluation_materials import _active_profile


class Credentials:
    def __init__(self, available: bool = True):
        self.value = available

    def available(self, profile_id: str, platform: str) -> bool:
        return self.value


@dataclass
class Submitter:
    result: SubmissionResult
    calls: int = 0

    def submit(self, application_id: str) -> SubmissionResult:
        self.calls += 1
        return self.result


def _application(client, tmp_path, monkeypatch, suffix: str = "1") -> dict:
    monkeypatch.setenv("SCOUT_STORAGE_DIR", str(tmp_path))
    monkeypatch.setattr("backend.app.main.keyring.set_password", lambda *args, **kwargs: None)
    profile_id = _active_profile(client)
    client.put(f"/profiles/{profile_id}/platforms/gupy/credential", json={"username": "fixture", "secret": "fixture"})
    client.patch(f"/profiles/{profile_id}/platforms/gupy", json={"submission_enabled": True})
    evaluation = client.post(
        f"/profiles/{profile_id}/evaluations",
        json={"job": {"source": "gupy", "url": f"https://example.test/submission/{suffix}", "title": "Python", "description": "Python APIs remoto"}},
    ).json()
    resume = client.post(f"/profiles/{profile_id}/evaluations/{evaluation['id']}/materials", json={}).json()["resume"]
    return client.post(f"/profiles/{profile_id}/applications", json={"evaluation_id": evaluation["id"], "platform": "gupy", "resume_id": resume["id"]}).json()


def _session(client):
    override = next(iter(client.app.dependency_overrides.values()))
    generator = override()
    return generator, next(generator)


def test_submission_is_idempotent_after_success(client, tmp_path, monkeypatch) -> None:
    app = _application(client, tmp_path, monkeypatch)
    generator, session = _session(client)
    submitter = Submitter(SubmissionResult("submitted", reference="receipt-1"))
    try:
        first = execute_submission(session, app["id"], submitter, Credentials())
        second = execute_submission(session, app["id"], submitter, Credentials())
        assert first.status == ApplicationStatus.SUBMITTED
        assert second.status == ApplicationStatus.SUBMITTED
        assert submitter.calls == 1
        logs = client.get(f"/profiles/{app['profile_id']}/audit-logs").json()
        assert [item["event_type"] for item in logs].count("candidatura_automatica_enviada") == 1
    finally:
        generator.close()


def test_unknown_after_submit_never_retries(client, tmp_path, monkeypatch) -> None:
    app = _application(client, tmp_path, monkeypatch, "unknown")
    generator, session = _session(client)
    submitter = Submitter(SubmissionResult("unknown_after_submit", error_code="timeout_pos_clique"))
    try:
        first = execute_submission(session, app["id"], submitter, Credentials())
        second = execute_submission(session, app["id"], submitter, Credentials())
        assert first.status == ApplicationStatus.UNKNOWN
        assert second.status == ApplicationStatus.UNKNOWN
        assert submitter.calls == 1
        queue = client.get(f"/profiles/{app['profile_id']}/manual-review").json()
        assert any(item["reason"] == "submissao_status_desconhecido" for item in queue)
    finally:
        generator.close()


def test_missing_credential_performs_no_external_call(client, tmp_path, monkeypatch) -> None:
    app = _application(client, tmp_path, monkeypatch, "credential")
    generator, session = _session(client)
    submitter = Submitter(SubmissionResult("submitted"))
    try:
        result = execute_submission(session, app["id"], submitter, Credentials(False))
        assert result.status == ApplicationStatus.MANUAL_REVIEW
        assert result.last_error_code == "conta_nao_configurada"
        assert submitter.calls == 0
    finally:
        generator.close()


def test_daily_slot_is_reserved_before_second_submission(client, tmp_path, monkeypatch) -> None:
    first_app = _application(client, tmp_path, monkeypatch, "limit-1")
    profile_id = first_app["profile_id"]
    client.put(f"/profiles/{profile_id}/safety/daily-limit", json={"limit": 1})
    evaluation = client.post(
        f"/profiles/{profile_id}/evaluations",
        json={"job": {"source": "gupy", "url": "https://example.test/submission/limit-2", "title": "Python", "description": "Python APIs remoto"}},
    ).json()
    resume = client.post(f"/profiles/{profile_id}/evaluations/{evaluation['id']}/materials", json={}).json()["resume"]
    second_app = client.post(f"/profiles/{profile_id}/applications", json={"evaluation_id": evaluation["id"], "platform": "gupy", "resume_id": resume["id"]}).json()
    generator, session = _session(client)
    submitter = Submitter(SubmissionResult("submitted", reference="ok"))
    try:
        assert execute_submission(session, first_app["id"], submitter, Credentials()).status == ApplicationStatus.SUBMITTED
        blocked = execute_submission(session, second_app["id"], submitter, Credentials())
        assert blocked.status == ApplicationStatus.MANUAL_REVIEW
        assert blocked.last_error_code == "teto_diario_atingido"
        assert submitter.calls == 1
    finally:
        generator.close()


def test_linkedin_manual_job_cannot_enter_submission(client, tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("SCOUT_STORAGE_DIR", str(tmp_path))
    profile_id = _active_profile(client)
    evaluation = client.post(
        f"/profiles/{profile_id}/manual-jobs",
        json={"title": "Vaga manual", "description": "Python APIs remoto"},
    ).json()
    resume = client.post(f"/profiles/{profile_id}/evaluations/{evaluation['id']}/materials", json={}).json()["resume"]
    response = client.post(f"/profiles/{profile_id}/applications", json={"evaluation_id": evaluation["id"], "platform": "gupy", "resume_id": resume["id"]})
    assert response.status_code == 409


def test_expired_pre_submit_lease_is_released_without_external_call(client, tmp_path, monkeypatch) -> None:
    app = _application(client, tmp_path, monkeypatch, "expired")
    generator, session = _session(client)
    try:
        claimed = claim_submission(session, app["id"], Credentials(), now=datetime.now(UTC) - timedelta(hours=1))
        released = mark_submitting(session, claimed.application.id, claimed.application.lease_token, Credentials())
        assert released.status == ApplicationStatus.READY
        assert released.last_error_code == "lease_expirado_pre_envio"
    finally:
        generator.close()


def test_active_lease_is_not_reused_by_a_duplicate_worker(client, tmp_path, monkeypatch) -> None:
    app = _application(client, tmp_path, monkeypatch, "active-lease")
    generator, session = _session(client)
    submitter = Submitter(SubmissionResult("submitted", reference="nao-deve-enviar"))
    try:
        claimed = claim_submission(session, app["id"], Credentials())
        duplicate = execute_submission(session, claimed.application.id, submitter, Credentials())
        assert duplicate.status == ApplicationStatus.RESERVED
        assert duplicate.lease_token == claimed.application.lease_token
        assert claimed.acquired is True
        assert duplicate.attempt_count == 1
        assert submitter.calls == 0
    finally:
        generator.close()


def test_account_flag_cannot_be_faked_by_platform_patch(client) -> None:
    profile_id = _active_profile(client)
    response = client.patch(f"/profiles/{profile_id}/platforms/gupy", json={"account_configured": True})
    assert response.status_code == 200
    assert response.json()["account_configured"] is False


def test_second_human_challenge_blocks_only_profile_platform(client, tmp_path, monkeypatch) -> None:
    first_app = _application(client, tmp_path, monkeypatch, "challenge-1")
    profile_id = first_app["profile_id"]
    evaluation = client.post(
        f"/profiles/{profile_id}/evaluations",
        json={"job": {"source": "gupy", "url": "https://example.test/submission/challenge-2", "title": "Python", "description": "Python APIs remoto"}},
    ).json()
    resume = client.post(f"/profiles/{profile_id}/evaluations/{evaluation['id']}/materials", json={}).json()["resume"]
    second_app = client.post(f"/profiles/{profile_id}/applications", json={"evaluation_id": evaluation["id"], "platform": "gupy", "resume_id": resume["id"]}).json()
    generator, session = _session(client)
    challenge = Submitter(SubmissionResult("human_challenge", challenge_type="captcha"))
    try:
        first = execute_submission(session, first_app["id"], challenge, Credentials())
        second = execute_submission(session, second_app["id"], challenge, Credentials())
        assert first.status == ApplicationStatus.WAITING_HUMAN
        assert second.status == ApplicationStatus.MANUAL_REVIEW
        platforms = client.get(f"/profiles/{profile_id}/platforms").json()
        assert n