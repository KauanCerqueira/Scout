def draft_payload(label: str) -> dict:
    return {
        "label": label,
        "profession": "Desenvolvimento",
        "target_roles": ["Desenvolvedor Python"],
        "locations": ["São Paulo, SP"],
        "work_models": ["remoto"],
        "known_gaps": ["Kubernetes"],
        "salary_min_brl": 5000,
        "salary_max_brl": 7000,
        "attributes": {"languages": ["Python"]},
    }


def create_draft(client, label: str) -> dict:
    response = client.post("/profiles", json=draft_payload(label))
    assert response.status_code == 201
    return response.json()


def test_profile_draft_persists_defaults_and_does_not_activate(client) -> None:
    profile = create_draft(client, "Perfil A")

    assert profile["status"] == "rascunho"
    settings = client.get(f"/profiles/{profile['id']}/settings")
    assert settings.status_code == 200
    assert settings.json() == {
        "profile_id": profile["id"],
        "application_mode": "manual",
        "score_threshold": 70,
        "daily_submission_limit": 10,
        "kill_switch_enabled": False,
    }


def test_settings_and_audit_are_isolated_by_profile(client) -> None:
    profile_a = create_draft(client, "Perfil A")
    profile_b = create_draft(client, "Perfil B")

    response = client.patch(
        f"/profiles/{profile_a['id']}/settings",
        json={"kill_switch_enabled": True, "daily_submission_limit": 4},
    )
    assert response.status_code == 200
    assert response.json()["kill_switch_enabled"] is True
    assert response.json()["daily_submission_limit"] == 4

    settings_b = client.get(f"/profiles/{profile_b['id']}/settings")
    assert settings_b.json()["kill_switch_enabled"] is False
    assert settings_b.json()["daily_submission_limit"] == 10

    logs_a = client.get(f"/profiles/{profile_a['id']}/audit-logs")
    logs_b = client.get(f"/profiles/{profile_b['id']}/audit-logs")
    assert len(logs_a.json()) == 1
    assert logs_b.json() == []


def test_profile_edits_create_an_immutable_new_version(client) -> None:
    profile = create_draft(client, "Perfil original")
    updated = draft_payload("Perfil atualizado")
    updated["attributes"] = {"languages": ["Python", "SQL"]}

    response = client.put(f"/profiles/{profile['id']}", json=updated)
    assert response.status_code == 200
    assert response.json()["version_number"] == 2
    assert response.json()["label"] == "Perfil atualizado"

    read = client.get(f"/profiles/{profile['id']}")
    assert read.json()["version_number"] == 2
    assert read.json()["current_version_id"] != profile["current_version_id"]

    versions = client.get(f"/profiles/{profile['id']}/versions")
    assert versions.status_code == 200
    assert [version["number"] for version in versions.json()] == [2, 1]
    assert versions.json()[0]["attributes"] == {"languages": ["Python", "SQL"]}
    assert versions.json()[1]["attributes"] == {"languages": ["Python"]}


def test_profile_version_history_is_isolated(client) -> None:
    profile_a = create_draft(client, "Perfil A")
    profile_b = create_draft(client, "Perfil B")

    versions_a = client.get(f"/profiles/{profile_a['id']}/versions").json()
    versions_b = client.get(f"/profiles/{profile_b['id']}/versions").json()

    assert {version["profile_id"] for version in versions_a} == {profile_a["id"]}
    assert {version["profile_id"] for version in versions_b} == {profile_b["id"]}


def test_unknown_profile_never_returns_other_profile_data(client) -> None:
    create_draft(client, "Perfil A")
    response = client.get("/profiles/id-inexistente/settings")
    assert response.status_code == 404


def test_deleting_a_profile_removes_it_and_its_settings(client) -> None:
    profile = create_draft(client, "Perfil descartável")

    deleted = client.delete(f"/profiles/{profile['id']}")
    assert deleted.status_code == 204
    assert client.get(f"/profiles/{profile['id']}").status_code == 404
    assert client.get(f"/profiles/{profile['id']}/settings").status_code == 404


def test_deleting_a_profile_does_not_affect_other_profiles(client) -> None:
    profile_a = create_draft(client, "Perfil A")
    profile_b = create_draft(client, "Perfil B")

    client.delete(f"/profiles/{profile_a['id']}")

    assert client.get(f"/profiles/{profile_a['id']}").status_code == 404
    assert client.get(f"/profiles/{profile_b['id']}").status_code == 200


def test_deleting_unknown_profile_returns_404(client) -> None:
    assert client.delete("/profiles/id-inexistente").status_code == 404
