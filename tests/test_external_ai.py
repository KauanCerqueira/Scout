from backend.app.core import external_ai


class _SearchResponse:
    def __init__(self, results: list[dict]) -> None:
        self._results = results

    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict:
        return {"results": self._results}


def test_salary_research_requires_two_independent_sources_and_allowed_citations(monkeypatch) -> None:
    results = [
        {"url": "https://salarios.example/a", "title": "Fonte A", "content": "R$ 6.000"},
        {"url": "https://mercado.example/b", "title": "Fonte B", "content": "R$ 9.000"},
    ]
    monkeypatch.setattr(external_ai, "_secret", lambda _service: "fixture-key")
    monkeypatch.setattr(external_ai.httpx, "post", lambda *_args, **_kwargs: _SearchResponse(results))
    monkeypatch.setattr(
        external_ai,
        "_deepseek_json",
        lambda _system, _user: {
            "suggested_min_brl": 6000,
            "suggested_max_brl": 9000,
            "citations": [results[0]["url"], results[1]["url"]],
        },
    )

    result = external_ai.external_salary_research("Desenvolvedor Python", "Brasil")

    assert result["manual_salary_required"] is False
    assert result["suggested_min_brl"] == 6000
    assert result["suggested_max_brl"] == 9000
    assert {item["source"] for item in result["evidence"]} == {"salarios.example", "mercado.example"}
    assert all("content" not in item for item in result["evidence"])


def test_salary_research_rejects_multiple_results_from_same_domain(monkeypatch) -> None:
    results = [
        {"url": "https://salarios.example/a", "title": "Fonte A", "content": "R$ 6.000"},
        {"url": "https://salarios.example/b", "title": "Fonte B", "content": "R$ 9.000"},
    ]
    monkeypatch.setattr(external_ai, "_secret", lambda _service: "fixture-key")
    monkeypatch.setattr(external_ai.httpx, "post", lambda *_args, **_kwargs: _SearchResponse(results))

    result = external_ai.external_salary_research("Desenvolvedor Python", "Brasil")

    assert result["origin"] == "insuficiente"
    assert result["manual_salary_required"] is True
    assert result["suggested_min_brl"] is None
    assert result["suggested_max_brl"] is None
