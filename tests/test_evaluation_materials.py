from io import BytesIO

from docx import Document


def _resume() -> bytes:
    document = Document()
    document.add_paragraph("ExperiÃªncia confirmada em Python e APIs.")
    stream = BytesIO()
    document.save(stream)
    return stream.getvalue()


def _active_profile(client) -> str:
    wizard = client.post("/profiles/onboarding", json={"label": "Pessoa", "profession": "Desenvolvimento", "external_processing_notice_shown": True}).json()
    profile_id, wizard_id = wizard["profile_id"], wizard["id"]
    uploaded = client.post(
        f"/profiles/{profile_id}/onboarding/{wizard_id}/resume",
        files={"file": ("cv.docx", _resume(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
    )
    assert uploaded.status_code == 200
    client.put(f"/profiles/{profile_id}/onboarding/{wizard_id}/answers", json={"answers": {}, "confirmed_gap_ids": [], "rejected_gap_ids": []})
    client.post(f"/profiles/{profile_id}/onboarding/{wizard_id}/salary-research", json={"target_role": "Desenvolvedor Python", "location": "Brasil"})
    confirmed = client.post(
        f"/profiles/{profile_id}/onboarding/{wizard_id}/confirm",
        json={
            "label": "Pessoa",
            "profession": "Desenvolvimento",
            "target_roles": ["Desenvolvedor Python"],
            "locations": ["Brasil"],
            "work_models": ["remoto"],
            "salary_min_brl": 5000,
            "salary_max_brl": 8000,
            "application_mode": "automatico",
            "attributes": {"competencias": ["Python", "APIs"], "disponibilidade": "imediata"},
        },
    )
    assert confirmed.status_code == 200
    return profile_id


def test_evaluation_and_ats_materials_are_versioned(client, tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("SCOUT_STORAGE_DIR", str(tmp_path))
    profile_id = _active_profile(client)
    evaluated = client.post(
        f"/profiles/{profile_id}/evaluations",
        json={"job": {"source": "fixture", "url": "https://example.test/job/1", "title": "Python", "description": "Python APIs remoto", "work_model": "remoto"}},
    )
    assert evaluated.status_code == 201
    assert evaluated.json()["score"] == 100
    evaluation_id = evaluated.json()["id"]
    materials = client.post(
        f"/profiles/{profile_id}/evaluations/{evaluation_id}/materials",
        json={"screening_questions": ["Qual sua pretensÃ£o salarial?", "Qual sua disponibilidade?"]},
    )
    assert materials.status_code == 201
    body = materials.json()
    assert len(body["resume"]["sha256"]) == 64
    assert "R$" in body["answers"][0]["answer"]
    download = client.get(f"/profiles/{profile_id}/resumes/{body['resume']['id']}/download")
    assert download.status_code == 200
    document = Document(BytesIO(download.content))
    assert len(document.tables) == 0
    text = "\n".join(paragraph.text for paragraph in document.paragraphs)
    assert "Python" in text


def test_resume_download_isolated_by_profile(client, tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("SCOUT_STORAGE_DIR", str(tmp_path))
    profile_a = _active_profile(client)
    profile_b = _active_profile(client)
    evaluation = client.post(
        f"/profiles/{profile_a}/evaluations",
        json={"job": {"source": "fixture", "url": "https://example.test/job/2", "title": "Python", "description": "Python APIs remoto"}},
    ).json()
    resume = client.post(f"/profiles/{profile_a}/evaluations/{evaluation['id']}/materials", json={}).json()["resume"]
    assert client.get(f"/profiles/{profile_b}/resumes/{resume['id']}/download").status_code == 404


def test_editing_active_profile_keeps_new_version_eligible_for_scoring_and_materials(client, tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("SCOUT_STORAGE_DIR", str(tmp_path))
    profile_id = _active_profile(client)
    current = client.get(f"/profiles/{profile_id}/versions").json()[0]
    updated = client.put(
        f"/profiles/{profile_id}",
        json={
            "label": "Pessoa atualizada",
            "profession": current["profession"],
            "target_roles": current["target_roles"],
            "locations": current["locations"],
            "work_models": current["work_models"],
            "known_gaps": current["known_gaps"],
            "salary_min_brl": current["salary_min_brl"],
            "salary_max_brl": current["salary_max_brl"],
            "attributes": current["attributes"],
        },
    )
    assert updated.status_code == 200
    assert updated.json()["status"] == "ativo"
    latest = client.get(f"/profiles/{profile_id}/versions").json()[0]
    assert latest["confirmed_at"] is not None

    evaluation = client.post(
        f"/profiles/{profile_id}/evaluations",
        json={"job": {"source": "fixture", "url": "https://example.test/job/after-edit", "title": "Python", "description": "Python APIs remoto", "work_model": "remoto"}},
    )
    assert evaluation.status_code == 201
    assert evaluation.json()["profile_version_id"] == latest["id"]
    materials = client.post(
        f"/profiles/{profile_id}/evaluations/{evaluation.json()['id']}/materials",
        json={},
    )
    assert materials.status_code == 201
