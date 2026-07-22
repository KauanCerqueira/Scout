from pathlib import Path

import pytest

from backend.app.workers.discovery import PLATFORMS, parse_jobs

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
