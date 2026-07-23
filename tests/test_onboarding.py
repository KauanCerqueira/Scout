from io import BytesIO

from docx import Document


def _docx_bytes() -> bytes:
    document = Document()
    document.add_paragraph("Pessoa candidata com experiÃªncia confirmada em desenvolvimento.")
    content = BytesIO()
    document.save(content)
    return content.getvalue()


def test_onboarding_requires_notice_and_confirmation_before_activation(client, monkeypatch) -> None:
    monkeypatch.setattr("backend.app.core.onboarding.external_salary_research", lambda _role, _location: {"origin": "insuficiente", "evidence": [], "suggested_min_brl": None, "suggested_max_brl": None, "manual_salary_required": True})
    monkeypatch.setattr("backend.app.core.onboarding.estimate_salary_unverified", lambda _role, _location: (_ for _ in ()).throw(ValueError("AI indisponivel no teste")))
    without_notice = client.post(
        "/profiles/onboarding",
        json={"label": "Kauan", "profession": "Desenvolvimento", "external_processing_notice_shown": False},
    )
    assert without_notice.status_code == 201
    blocked = client.post(
        f"/profiles/{without_notice.json()['profile_id']}/onboarding/{without_notice.json()['id']}/resume",
        files={"file": ("cv.docx", _docx_bytes(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
    )
    assert blocked.status_code == 409

    created = client.post(
        "/profiles/onboarding",
        json={"label": "Bianca", "profession": "JurÃ­dico", "external_processing_notice_shown": True},
    ).json()
    profile_id, onboarding_id = created["profile_id"], created["id"]
    uploaded = client.post(
        f"/profiles/{profile_id}/onboarding/{onboarding_id}/resume",
        files={"file": ("cv.docx", _docx_bytes(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
    )
    assert uploaded.status_code == 200
    assert uploaded.json()["stage"] == "perguntas"

    pending = client.post(
        f"/profiles/{profile_id}/onboarding/{onboarding_id}/confirm",
        json={"label": "Bianca", "profession": "JurÃ­dico", "target_roles": ["Assistente JurÃ­dica"], "locations": ["SÃ£o Paulo"], "work_models": ["hÃ­brido"], "salary_min_brl": 3000, "salary_max_brl": 5000, "application_mode": "manual"},
    )
    assert pending.status_code == 409

    answered = client.put(
        f"/profiles/{profile_id}/onboarding/{onboarding_id}/answers",
        json={"answers": {"target_roles": ["Assistente JurÃ­dica"]}, "confirmed_gap_ids": [], "rejected_gap_ids": []},
    )
    assert answered.status_code == 200
    researched = client.post(
        f"/profiles/{profile_id}/onboarding/{onboarding_id}/salary-research",
        json={"target_role": "Assistente JurÃ­dica"},
    )
    assert researched.json()["salary_research"]["manual_salary_required"] is True
    confirmed = client.post(
        f"/profiles/{profile_id}/onboarding/{onboarding_id}/confirm",
        json={"label": "Bianca", "profession": "JurÃ­dico", "target_roles": ["Assistente JurÃ­dica"], "locations": ["SÃ£o Paulo"], "work_models": ["hÃ­brido"], "salary_min_brl": 3000, "salary_max_brl": 5000, "application_mode": "manual"},
    )
    assert confirmed.status_code == 200
    assert client.get(f"/profiles/{profile_id}").json()["status"] == "ativo"


def test_onboarding_session_is_isolated_by_profile(client) -> None:
    first = client.post("/profiles/onboarding", json={"label": "A", "profession": "Dev", "external_processing_notice_shown": True}).json()
    second = client.post("/profiles/onboarding", json={"label": "B", "profession": "Legal", "external_processing_notice_shown": True}).json()
    response = client.get(f"/profiles/{second['profile_id']}/onboarding/{first['id']}")
    assert response.status_code == 404
    assert [item["id"] for item in client.get(f"/profiles/{first['profile_id']}/onboarding").json()] == [first["id"]]
    assert [item["id"] for item in client.get(f"/profiles/{second['profile_id']}/onboarding").json()] == [second["id"]]


def test_suggested_gaps_require_individual_decisions_and_matching_confirmation(client, monkeypatch) -> None:
    monkeypatch.setattr(
        "backend.app.core.onboarding.extract_resume_proposal",
        lambda _text: {
            "attributes": {"experiencia_confirmada": ["Python"]},
            "target_roles_suggested": ["Desenvolvedor Python"],
            "locations_suggested": ["Brasil"],
            "proposed_gaps": [
                {"id": "gap-k8s", "label": "Kubernetes"},
                {"id": "gap-aws", "label": "AWS"},
            ],
        },
    )
    monkeypatch.setattr("backend.app.core.onboarding.generate_profile_questions", lambda _proposal: [])
    monkeypatch.setattr(
        "backend.app.core.onboarding.external_salary_research",
        lambda _role, _location: {
            "origin": "insuficiente",
            "evidence": [],
            "suggested_min_brl": None,
            "suggested_max_brl": None,
            "manual_salary_required": True,
        },
    )
    monkeypatch.setattr("backend.app.core.onboarding.estimate_salary_unverified", lambda _role, _location: (_ for _ in ()).throw(ValueError("AI indisponivel no teste")))

    wizard = client.post(
        "/profiles/onboarding",
        json={"label": "Pessoa", "profession": "Desenvolvimento", "external_processing_notice_shown": True},
    ).json()
    profile_id, onboarding_id = wizard["profile_id"], wizard["id"]
    uploaded = client.post(
        f"/profiles/{profile_id}/onboarding/{onboarding_id}/resume",
        files={"file": ("cv.docx", _docx_bytes(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
    ).json()
    assert len(uploaded["extracted_proposal"]["proposed_gaps"]) == 2

    client.put(
        f"/profiles/{profile_id}/onboarding/{onboarding_id}/answers",
        json={"answers": {}, "confirmed_gap_ids": ["gap-k8s"], "rejected_gap_ids": []},
    )
    client.post(
        f"/profiles/{profile_id}/onboarding/{onboarding_id}/salary-research",
        json={"target_role": "Desenvolvedor Python", "location": "Brasil"},
    )
    incomplete = client.post(
        f"/profiles/{profile_id}/onboarding/{onboarding_id}/confirm",
        json={"label": "Pessoa", "profession": "Desenvolvimento", "target_roles": ["Desenvolvedor Python"], "locations": ["Brasil"], "work_models": ["remoto"], "salary_min_brl": 5000, "salary_max_brl": 8000, "application_mode": "manual", "confirmed_gap_ids": ["gap-k8s"], "attributes": uploaded["extracted_proposal"]["attributes"]},
    )
    assert incomplete.status_code == 409

    client.put(
        f"/profiles/{profile_id}/onboarding/{onboarding_id}/answers",
        json={"answers": {}, "confirmed_gap_ids": ["gap-k8s"], "rejected_gap_ids": ["gap-aws"]},
    )
    client.post(
        f"/profiles/{profile_id}/onboarding/{onboarding_id}/salary-research",
        json={"target_role": "Desenvolvedor Python", "location": "Brasil"},
    )
    divergent = client.post(
        f"/profiles/{profile_id}/onboarding/{onboarding_id}/confirm",
        json={"label": "Pessoa", "profession": "Desenvolvimento", "target_roles": ["Desenvolvedor Python"], "locations": ["Brasil"], "work_models": ["remoto"], "salary_min_brl": 5000, "salary_max_brl": 8000, "application_mode": "manual", "confirmed_gap_ids": [], "attributes": uploaded["extracted_proposal"]["attributes"]},
    )
    assert divergent.status_code == 409

    confirmed = client.post(
        f"/profiles/{profile_id}/onboarding/{onboarding_id}/confirm",
        json={"label": "Pessoa", "profession": "Desenvolvimento", "target_roles": ["Desenvolvedor Python"], "locations": ["Brasil"], "work_models": ["remoto"], "salary_min_brl": 5000, "salary_max_brl": 8000, "application_mode": "manual", "confirmed_gap_ids": ["gap-k8s"], "attributes": uploaded["extracted_proposal"]["attributes"]},
    )
    assert confirmed.status_code == 200
    assert client.get(f"/profiles/{profile_id}").json()["status"] == "ativo"


def test_onboarding_creation_does_not_require_name_or_profession(client) -> None:
    created = client.post("/profiles/onboarding", json={"external_processing_notice_shown": True})
    assert created.status_code == 201


def test_resume_upload_extracts_name_and_profession(client, monkeypatch) -> None:
    monkeypatch.setattr(
        "backend.app.core.onboarding.extract_resume_proposal",
        lambda _text: {
            "full_name": "Bianca Luna",
            "profession_headline": "Assistente JurÃ­dica",
            "attributes": {},
            "target_roles_suggested": ["Assistente JurÃ­dica"],
            "locations_suggested": ["SÃ£o Paulo"],
            "proposed_gaps": [],
        },
    )
    monkeypatch.setattr("backend.app.core.onboarding.generate_profile_questions", lambda _proposal: [])

    wizard = client.post("/profiles/onboarding", json={"external_processing_notice_shown": True}).json()
    uploaded = client.post(
        f"/profiles/{wizard['profile_id']}/onboarding/{wizard['id']}/resume",
        files={"file": ("cv.docx", _docx_bytes(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
    ).json()
    assert uploaded["extracted_proposal"]["full_name"] == "Bianca Luna"
    assert uploaded["extracted_proposal"]["profession_headline"] == "Assistente JurÃ­dica"


def test_salary_research_falls_back_to_unverified_ai_estimate(client, monkeypatch) -> None:
    monkeypatch.setattr(
        "backend.app.core.onboarding.extract_resume_proposal",
        lambda _text: {"attributes": {}, "target_roles_suggested": ["Assistente JurÃ­dica"], "locations_suggested": ["Brasil"], "proposed_gaps": []},
    )
    monkeypatch.setattr("backend.app.core.onboarding.generate_profile_questions", lambda _proposal: [])
    monkeypatch.setattr(
        "backend.app.core.onboarding.external_salary_research",
        lambda _role, _location: {"origin": "insuficiente", "evidence": [], "suggested_min_brl": None, "suggested_max_brl": None, "manual_salary_required": True},
    )
    monkeypatch.setattr(
        "backend.app.core.onboarding.estimate_salary_unverified",
        lambda _role, _location: {"origin": "estimativa_ia", "evidence": [], "manual_salary_required": False, "unverified": True, "suggested_min_brl": 3000, "suggested_max_brl": 5000},
    )

    wizard = client.post("/profiles/onboarding", json={"external_processing_notice_shown": True}).json()
    profile_id, onboarding_id = wizard["profile_id"], wizard["id"]
    client.post(
        f"/profiles/{profile_id}/onboarding/{onboarding_id}/resume",
        files={"file": ("cv.docx", _docx_bytes(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
    )
    researched = client.post(
        f"/profiles/{profile_id}/onboarding/{onboarding_id}/salary-research",
        json={"target_role": "Assistente JurÃ­dica"},
    ).json()

    sr = researched["salary_research"]
    assert sr["origin"] == "estimativa_ia"
    assert sr["unverified"] is True
    assert sr["manual_salary_required"] is False
    assert sr["suggested_min_brl"] == 3000
    assert sr["suggested_max_brl"] == 5000


def test_career_suggestions_are_grounded_and_cached(client, monkeypatch) -> None:
    call_count = {"suggest": 0}

    monkeypatch.setattr(
        "backend.app.core.onboarding.extract_resume_proposal",
        lambda _text: {
            "full_name": "Pessoa",
            "profession_headline": "Desenvolvedora",
            "attributes": {"experiencia_confirmada": ["Python"]},
            "target_roles_suggested": ["Desenvolvedora Python"],
            "locations_suggested": ["Brasil"],
            "proposed_gaps": [],
        },
    )
    monkeypatch.setattr("backend.app.core.onboarding.generate_profile_questions", lambda _proposal: [])

    def fake_suggest(_proposal: dict) -> list[dict]:
        call_count["suggest"] += 1
        return [{"role": "Desenvolvedora Python Pleno", "reason": "Experiencia confirmada em Python", "possible_gaps": []}]

    monkeypatch.setattr("backend.app.core.onboarding.suggest_career_paths", fake_suggest)
    monkeypatch.setattr(
        "backend.app.core.onboarding.external_salary_research",
        lambda _role, _location: {"origin": "insuficiente", "evidence": [], "suggested_min_brl": None, "suggested_max_brl": None, "manual_salary_required": True},
    )
    monkeypatch.setattr("backend.app.core.onboarding.estimate_salary_unverified", lambda _role, _location: (_ for _ in ()).throw(ValueError("AI indisponivel no teste")))

    wizard = client.post("/profiles/onboarding", json={"external_processing_notice_shown": True}).json()
    profile_id, onboarding_id = wizard["profile_id"], wizard["id"]
    client.post(
        f"/profiles/{profile_id}/onboarding/{onboarding_id}/resume",
        files={"file": ("cv.docx", _docx_bytes(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
    )

    first = client.post(f"/profiles/{profile_id}/onboarding/{onboarding_id}/career-suggestions").json()
    suggestions = first["extracted_proposal"]["career_suggestions"]
    assert len(suggestions) == 1
    assert suggestions[0]["role"] == "Desenvolvedora Python Pleno"
    assert "reason" in suggestions[0]
    assert suggestions[0]["salary_research"]["manual_salary_required"] is True
    assert call_count["suggest"] == 1

    second = client.post(f"/profiles/{profile_id}/onboarding/{onboarding_id}/career-suggestions").json()
    assert second["extracted_proposal"]["career_suggestions"] == suggestions
    assert call_count["suggest"] == 1


def test_career_suggestions_aggregate_deduplicated_gaps_for_confirmation(client, monkeypatch) -> None:
    monkeypatch.setattr(
        "backend.app.core.onboarding.extract_resume_proposal",
        lambda _text: {
            "attributes": {"experiencia_confirmada": ["Python"]},
            "target_roles_suggested": ["Desenvolvedora Python"],
            "locations_suggested": ["Brasil"],
            "proposed_gaps": [],
        },
    )
    monkeypatch.setattr("backend.app.core.onboarding.generate_profile_questions", lambda _proposal: [])
    monkeypatch.setattr(
        "backend.app.core.onboarding.suggest_career_paths",
        lambda _proposal: [
            {
                "role": "Desenvolvedora Backend .NET",
                "reason": "Experiencia com .NET",
                "possible_gaps": [{"label": "Certificacao AWS", "reason": "Comum nesse tipo de vaga"}],
            },
            {
                "role": "DevOps Engineer",
                "reason": "Experiencia com Docker",
                "possible_gaps": [
                    {"label": "certificacao aws", "reason": "Duplicado por case, deve ser ignorado"},
                    {"label": "Kubernetes em producao", "reason": "Comum nesse cargo"},
                ],
            },
        ],
    )
    monkeypatch.setattr(
        "backend.app.core.onboarding.external_salary_research",
        lambda _role, _location: {"origin": "insuficiente", "evidence": [], "suggested_min_brl": None, "suggested_max_brl": None, "manual_salary_required": True},
    )
    monkeypatch.setattr("backend.app.core.onboarding.estimate_salary_unverified", lambda _role, _location: (_ for _ in ()).throw(ValueError("AI indisponivel no teste")))

    wizard = client.post("/profiles/onboarding", json={"external_processing_notice_shown": True}).json()
    profile_id, onboarding_id = wizard["profile_id"], wizard["id"]
    client.post(
        f"/profiles/{profile_id}/onboarding/{onboarding_id}/resume",
        files={"file": ("cv.docx", _docx_bytes(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
    )

    result = client.post(f"/profiles/{profile_id}/onboarding/{onboarding_id}/career-suggestions").json()
    gaps = result["extracted_proposal"]["proposed_gaps"]

    assert len(gaps) == 2
    labels = {gap["label"] for gap in gaps}
    assert labels == {"Certificacao AWS", "Kubernetes em producao"}
    assert all(gap.get("id") for gap in gaps)
    assert len({gap["id"] for gap in gaps}) == 2

    # As sugestões de gap viram parte normal do fluxo de decisão de gaps.
    gap_id = gaps[0]["id"]
    answered = client.put(
        f"/profiles/{profile_id}/onboarding/{onboarding_id}/answers",
        json={"answers": {}, "confirmed_gap_ids": [gap_id], "rejected_gap_ids": [gaps[1]["id"]]},
    )
    assert answered.status_code == 200
    assert answered.json()["answers"]["known_gaps"] == [gaps[0]["label"]]


def test_discard_onboarding_deletes_draft_profile(client) -> None:
    wizard = client.post("/profiles/onboarding", json={"external_processing_notice_shown": True}).json()
    profile_id, onboarding_id = wizard["profile_id"], wizard["id"]
    client.post(
        f"/profiles/{profile_id}/onboarding/{onboarding_id}/resume",
        files={"file": ("cv.docx", _docx_bytes(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
    )
    discarded = client.delete(f"/profiles/{profile_id}/onboarding/{onboarding_id}")
    assert discarded.status_code == 204
    assert client.get(f"/profiles/{profile_id}").status_code == 404
    assert client.get(f"/profiles/{profile_id}/onboarding/{onboarding_id}").status_code == 404
    assert client.delete(f"/profiles/{profile_id}/onboarding/{onboarding_id}").status_code == 404


def test_discard_onboarding_rejects_confirmed_session(client, monkeypatch) -> None:
    monkeypatch.setattr("backend.app.core.onboarding.external_salary_research", lambda _role, _location: {"origin": "insuficiente", "evidence": [], "suggested_min_brl": None, "suggested_max_brl": None, "manual_salary_required": True})
    monkeypatch.setattr("backend.app.core.onboarding.estimate_salary_unverified", lambda _role, _location: (_ for _ in ()).throw(ValueError("AI indisponivel no teste")))
    wizard = client.post("/profiles/onboarding", json={"external_processing_notice_shown": True}).json()
    profile_id, onboarding_id = wizard["profile_id"], wizard["id"]
    client.post(
        f"/profiles/{profile_id}/onboarding/{onboarding_id}/resume",
        files={"file": ("cv.docx", _docx_bytes(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
    )
    client.put(
        f"/profiles/{profile_id}/onboarding/{onboarding_id}/answers",
        json={"answers": {}, "confirmed_gap_ids": [], "rejected_gap_ids": []},
    )
    client.post(
        f"/profiles/{profile_id}/onboarding/{onboarding_id}/salary-research",
        json={"target_role": "Assistente JurÃ­dica"},
    )
    confirmed = client.post(
        f"/profiles/{profile_id}/onboarding/{onboarding_id}/confirm",
        json={"label": "Bianca", "profession": "JurÃ­dico", "target_roles": ["Assistente JurÃ­dica"], "locations": ["SÃ£o Paulo"], "work_models": ["hÃ­brido"], "salary_min_brl": 3000, "salary_max_brl": 5000, "application_mode": "manual"},
    )
    assert confirmed.status_code == 200
    blocked = client.delete(f"/profiles/{profile_id}/onboarding/{onboarding_id}")
    assert blocked.status_code == 409
    assert client.get(f"/profiles/{profile_id}").json()["status"] == "ativo"
