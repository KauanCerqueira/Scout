from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from html import escape
from urllib.parse import urljoin
from urllib.parse import quote_plus

from bs4 import BeautifulSoup
from fastapi import HTTPException
from sqlmodel import Session, select
from playwright.sync_api import sync_playwright

from ..core.evaluation_service import evaluate_job
from ..core.job_quality import looks_like_real_job
from ..core.models import ProfilePlatformConfig, ProfileStatus, SourceHealth
from ..core.schemas import EvaluationCreate, JobCreate
from ..core.services import get_current_version_or_404, get_profile_or_404
from ..core.constants import SUPPORTED_PLATFORMS

PLATFORMS = SUPPORTED_PLATFORMS
SEARCH_URLS = {
    "gupy": "https://portal.gupy.io/job-search?searchTerm={query}",
    "kenoby": "https://jobs.kenoby.com/?search={query}",
    "inhire": "https://www.inhire.com.br/vagas?search={query}",
    "indeed": "https://br.indeed.com/jobs?q={query}&l={location}",
    "catho": "https://www.catho.com.br/vagas/{query}/",
    "vagas": "https://www.vagas.com.br/vagas-de-{query}",
}


@dataclass(frozen=True)
class DiscoveredJob:
    source: str
    url: str
    title: str
    company: str | None
    location: str | None
    work_model: str | None
    description: str
    salary_min_brl: int | None = None
    salary_max_brl: int | None = None


def parse_jobs(platform: str, html: str, base_url: str) -> list[DiscoveredJob]:
    if platform not in PLATFORMS:
        raise ValueError("Plataforma desconhecida")
    soup = BeautifulSoup(html, "html.parser")
    jobs: list[DiscoveredJob] = []
    for card in soup.select("[data-scout-job]"):
        link = card.select_one("a[href]")
        title = card.select_one("[data-title]")
        description = card.select_one("[data-description]")
        if link is None or title is None:
            continue
        jobs.append(
            DiscoveredJob(
                source=platform,
                url=urljoin(base_url, str(link.get("href"))),
                title=title.get_text(" ", strip=True),
                company=(card.select_one("[data-company]").get_text(" ", strip=True) if card.select_one("[data-company]") else None),
                location=(card.select_one("[data-location]").get_text(" ", strip=True) if card.select_one("[data-location]") else None),
                work_model=(card.select_one("[data-work-model]").get_text(" ", strip=True) if card.select_one("[data-work-model]") else None),
                description=description.get_text(" ", strip=True) if description else title.get_text(" ", strip=True),
            )
        )
    if not jobs:
        raise ValueError("Nenhuma vaga reconhecida; possível mudança de HTML")
    return jobs


def fetch_public_jobs(platform: str, query: str, location: str = "Brasil") -> list[DiscoveredJob]:
    """Navigate only public search pages; never logs in or touches LinkedIn."""
    if platform not in PLATFORMS:
        raise ValueError("Plataforma desconhecida")
    url = SEARCH_URLS[platform].format(query=quote_plus(query), location=quote_plus(location))
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(locale="pt-BR")
        page.goto(url, wait_until="domcontentloaded", timeout=60_000)
        page.wait_for_timeout(2_000)
        rows = page.locator("a[href]").evaluate_all(
            r"""anchors => anchors.map(a => ({href: a.href, title: (a.innerText || a.textContent || '').trim(), context: (a.parentElement?.innerText || '').trim()})).filter(x => x.title && (/\/jobs?\//i.test(x.href) || /\/vagas?\//i.test(x.href) || /viewjob/i.test(x.href)))"""
        )
        browser.close()
    seen: set[str] = set()
    jobs: list[DiscoveredJob] = []
    for row in rows:
        href = str(row.get("href", ""))
        title = " ".join(str(row.get("title", "")).split())[:300]
        if not href or not title or href in seen:
            continue
        if not looks_like_real_job(title, href):
            continue
        seen.add(href)
        jobs.append(DiscoveredJob(platform, href, title, None, location, None, " ".join(str(row.get("context", title)).split())[:10_000]))
    if not jobs:
        raise ValueError("Nenhuma vaga reconhecida; possível mudança de HTML")
    return jobs


def _health(session: Session, platform: str) -> SourceHealth:
    health = session.get(SourceHealth, platform)
    if health is None:
        health = SourceHealth(platform=platform)
        session.add(health)
        session.commit()
        session.refresh(health)
    return health


def record_failure(session: Session, platform: str, error: str) -> SourceHealth:
    health = _health(session, platform)
    health.consecutive_failures += 1
    health.updated_at = datetime.now(UTC)
    if health.consecutive_failures >= 3:
        health.active = False
        health.disabled_reason = f"parser: {error[:160]}"
    session.add(health)
    session.commit()
    return health


def _ensure_discovery_allowed(session: Session, profile_id: str, platform: str):
    if platform not in PLATFORMS:
        raise ValueError("Plataforma desconhecida")
    profile = get_profile_or_404(session, profile_id)
    if profile.status != ProfileStatus.ACTIVE:
        raise HTTPException(status_code=409, detail="Discovery exige perfil ativo")
    version = get_current_version_or_404(session, profile)
    if not version.target_roles:
        raise HTTPException(status_code=409, detail="Perfil sem cargos-alvo")
    config = session.exec(select(ProfilePlatformConfig).where(ProfilePlatformConfig.profile_id == profile_id, ProfilePlatformConfig.platform == platform)).first()
    if config is not None and not config.discovery_enabled:
        raise HTTPException(status_code=409, detail="Discovery desabilitado para o perfil/plataforma")
    health = _health(session, platform)
    if not health.active:
        raise HTTPException(status_code=409, detail="Fonte globalmente desabilitada")
    return version, health


def run_discovery_from_html(session: Session, profile_id: str, platform: str, html: str, base_url: str) -> list[str]:
    _, health = _ensure_discovery_allowed(session, profile_id, platform)
    try:
        discovered = parse_jobs(platform, html, base_url)
    except ValueError as exc:
        record_failure(session, platform, str(exc))
        raise
    evaluation_ids = []
    for job in discovered:
        evaluation = evaluate_job(session, profile_id, EvaluationCreate(job=JobCreate(**job.__dict__)))
        evaluation_ids.append(evaluation.id)
    health.consecutive_failures = 0
    health.last_success_at = datetime.now(UTC)
    health.updated_at = health.last_success_at
    session.add(health)
    session.commit()
    return evaluation_ids


def run_public_discovery(session: Session, profile_id: str, platform: str) -> list[str]:
    version, _ = _ensure_discovery_allowed(session, profile_id, platform)
    query = version.target_roles[0] if version.target_roles else version.profession
    location = version.locations[0] if version.locations else "Brasil"
    try:
        jobs = fetch_public_jobs(platform, query, location)
    except Exception as exc:
        record_failure(session, platform, str(exc))
        raise
    # Normalize the browser result into the same tested parser contract.
    cards = "".join(
        f'<article data-scout-job><a href="{escape(job.url, quote=True)}"><span data-title>{escape(job.title)}</span></a><span data-company>{escape(job.company or "")}</span><span data-location>{escape(job.location or "")}</span><p data-description>{escape(job.description)}</p></article>'
        for job in jobs
    )
    return run_discovery_from_html(session, profile_id, platform, cards, SEARCH_URLS[platform])
