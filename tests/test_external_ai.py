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
        {"url": "https://salarios.example/a", "title": "Fonte A", "content": "Salário mensal: R$ 6.000"},
        {"url": "https://mercado.example/b", "title": "Fonte B", "content": "Faixa salarial mensal: R$ 9.000"},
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
    assert all(item["salary_excerpts"] for item in result["evidence"])


def test_salary_research_rejects_multiple_results_from_same_domain(monkeypatch) -> None:
    results = [
        {"url": "https://salarios.example/a", "title": "Fonte A", "content": "Salário mensal: R$ 6.000"},
        {"url": "https://salarios.example/b", "title": "Fonte B", "content": "Salário mensal: R$ 9.000"},
    ]
    monkeypatch.setattr(external_ai, "_secret", lambda _service: "fixture-key")
    monkeypatch.setattr(external_ai.httpx, "post", lambda *_args, **_kwargs: _SearchResponse(results))

    result = external_ai.external_salary_research("Desenvolvedor Python", "Brasil")

    assert result["origin"] == "insuficiente"
    assert result["manual_salary_required"] is True
    assert result["suggested_min_brl"] is None
    assert result["suggested_max_brl"] is None


def test_salary_research_rejects_bounds_not_present_in_cited_evidence(monkeypatch) -> None:
    results = [
        {"url": "https://salarios.example/a", "title": "Fonte A", "content": "Salário mensal: R$ 6.000"},
        {"url": "https://mercado.example/b", "title": "Fonte B", "content": "Salário mensal: R$ 9.000"},
    ]
    monkeypatch.setattr(external_ai, "_secret", lambda _service: "fixture-key")
    monkeypatch.setattr(external_ai.httpx, "post", lambda *_args, **_kwargs: _SearchResponse(results))
    monkeypatch.setattr(
        external_ai,
        "_deepseek_json",
        lambda _system, _user: {
            "suggested_min_brl": 7000,
            "suggested_max_brl": 10000,
            "citations": [results[0]["url"], results[1]["url"]],
        },
    )

    result = external_ai.external_salary_research("Desenvolvedor Python", "Brasil")

    assert result["origin"] == "insuficiente"
    assert result["manual_salary_required"] is True
    assert result["suggested_min_brl"] is None
    assert result["suggested_max_brl"] is None


def test_salary_research_treats_subdomains_as_one_source(monkeypatch) -> None:
    results = [
        {"url": "https://salarios.example.com/a", "title": "Fonte A", "content": "Salário mensal: R$ 6.000"},
        {"url": "https://blog.example.com/b", "title": "Fonte B", "content": "Faixa salarial mensal: R$ 9.000"},
    ]
    monkeypatch.setattr(external_ai, "_secret", lambda _service: "fixture-key")
    monkeypatch.setattr(external_ai.httpx, "post", lambda *_args, **_kwargs: _SearchResponse(results))

    result = external_ai.external_salary_research("Desenvolvedor Python", "Brasil")

    assert result["origin"] == "insuficiente"
    assert result["manual_salary_required"] is True


def test_estimate_salary_unverified_marks_result_as_unverified(monkeypatch) -> None:
    monkeypatch.setattr(external_ai, "_secret", lambda _service: "fixture-key")
    monkeypatch.setattr(external_ai, "_deepseek_json", lambda _system, _user: {"suggested_min_brl": 5000, "suggested_max_brl": 8000})

    result = external_ai.estimate_salary_unverified("Desenvolvedor Python", "Brasil")

    assert result["origin"] == "estimativa_ia"
    assert result["unverified"] is True
    assert result["manual_salary_required"] is False
    assert result["suggested_min_brl"] == 5000
    assert result["suggested_max_brl"] == 8000
    assert result["evidence"] == []


def test_estimate_salary_unverified_rejects_malformed_numbers(monkeypatch) -> None:
    monkeypatch.setattr(external_ai, "_secret", lambda _service: "fixture-key")
    monkeypatch.setattr(external_ai, "_deepseek_json", lambda _system, _user: {"suggested_min_brl": 9000, "suggested_max_brl": 5000})

    try:
        external_ai.estimate_salary_unverified("Desenvolvedor Python", "Brasil")
        assert False, "deveria ter levantado ValueError para min > max"
    except ValueError:
        pass


def test_suggest_career_paths_returns_deepseek_suggestions(monkeypatch) -> None:
    monkeypatch.setattr(external_ai, "_secret", lambda _service: "fixture-key")
    monkeypatch.setattr(
        external_ai,
        "_deepseek_json",
        lambda _system, _user: {
            "career_suggestions": [
                {"role": "Desenvolvedora Python Pleno", "reason": "Experiencia confirmada em Python no curriculo"},
                {"role": "Engenheira de Automacao", "reason": "Projetos de automacao com Selenium/Playwright"},
            ]
        },
    )

    suggestions = external_ai.suggest_career_paths({"attributes": {"experiencia_confirmada": ["Python"]}})

    assert len(suggestions) == 2
    assert suggestions[0]["role"] == "Desenvolvedora Python Pleno"
    assert "reason" in suggestions[0]


def test_suggest_career_paths_returns_empty_list_for_malformed_response(monkeypatch) -> None:
    monkeypatch.setattr(external_ai, "_secret", lambda _service: "fixture-key")
    monkeypatch.setattr(external_ai, "_deepseek_json", lambda _system, _user: {"career_suggestions": "not-a-list"})

    assert external_ai.suggest_career_paths({}) == []


def test_salary_research_requires_both_sources_to_support_a_bound(monkeypatch) -> None:
    results = [
        {"url": "https://salarios.example/a", "title": "Fonte A", "content": "Faixa salarial mensal: R$ 6.000 a R$ 9.000"},
        {"url": "https://mercado.example/b", "title": "Fonte B", "content": "Outro salário mensal: R$ 50.000"},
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

    assert result["origin"] == "insuficiente"
    assert result["manual_salary_required"] is True
