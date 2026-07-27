from pathlib import Path

from backend.app.workers.discovery import run_discovery_from_html
from backend.app.core.job_quality import looks_like_real_job

from .test_discovery import _session
from .test_evaluation_materials import _active_profile


FIXTURES = Path(__file__).parent / "fixtures" / "discovery"


def test_generic_navigation_links_are_not_opportunities() -> None:
    assert not looks_like_real_job("BUSCAR VAGAS", "https://example.com/vagas/")
    assert not looks_like_real_job("Nosso negócio", "https://example.com/vagas/nosso-negocio")
    assert looks_like_real_job("Desenvolvedor Backend Pleno", "https://example.com/vagas/backend-pleno")


def test_discovery_run_is_started_on_demand_and_not_duplicated(client, monkeypatch) -> None:
    profile_id = _active_profile(client)
    queued: list[str] = []
    monkeypatch.setattr(
        "backend.app.main.discover_profile_run",
        lambda run_id: queued.append(run_id) or "rq-job",
    )

    first = client.post(f"/profiles/{profile_id}/discovery-runs")
    second = client.post(f"/profiles/{profile_id}/discovery-runs")

    assert first.status_code == 202
    assert second.status_code == 202
    assert first.json()["id"] == second.json()["id"]
    assert first.json()["status"] == "na_fila"
    assert len(first.json()["platforms"]) == 6
    assert queued == [first.json()["id"]]
    assert client.get(f"/profiles/{profile_id}/discovery-runs/latest").json()["id"] == first.json()["id"]


def test_opportunities_expose_discovered_jobs_but_hide_linkedin_manual(client) -> None:
    profile_id = _active_profile(client)
    generator, session = _session(client)
    try:
        html = (FIXTURES / "gupy.html").read_text(encoding="utf-8")
        evaluation_id = run_discovery_from_html(
            session,
            profile_id,
            "gupy",
            html,
            "https://jobs.example.test",
        )[0]
    finally:
        generator.close()

    manual = client.post(
        f"/profiles/{profile_id}/manual-jobs",
        json={"title": "Vaga do LinkedIn", "description": "Python remoto"},
    )
    assert manual.status_code == 201

    response = client.get(f"/profiles/{profile_id}/opportunities")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["source"] == "gupy"
    assert response.json()[0]["evaluation_id"] == evaluation_id

    detail = client.get(f"/profiles/{profile_id}/opportunities/{evaluation_id}")
    assert detail.status_code == 200
    assert detail.json()["title"]
