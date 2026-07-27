from backend.app.core.models import Profile


def test_user_can_register_login_logout_and_read_own_saas_state(client) -> None:
    registered = client.post(
        "/auth/register",
        json={"name": "Pessoa Teste", "email": "Pessoa@Example.com", "password": "senha-segura-123"},
    )
    assert registered.status_code == 201
    assert registered.json()["email"] == "pessoa@example.com"
    assert client.get("/auth/me").status_code == 200
    assert client.get("/me/profile").json() is None
    assert client.get("/me/subscription").json()["status"] == "trial"
    assert client.get("/me/usage").json() == {"totals": {}}

    assert client.post("/auth/logout").status_code == 204
    assert client.get("/auth/me").status_code == 401
    assert client.post(
        "/auth/login",
        json={"email": "pessoa@example.com", "password": "senha-segura-123"},
    ).status_code == 200


def test_authenticated_onboarding_creates_exactly_one_owned_profile(client) -> None:
    registered = client.post(
        "/auth/register",
        json={"name": "Dona do perfil", "email": "owner@example.com", "password": "senha-segura-123"},
    )
    user_id = registered.json()["id"]
    first = client.post("/me/onboarding", json={"external_processing_notice_shown": True})
    second = client.post("/me/onboarding", json={"external_processing_notice_shown": True})

    assert first.status_code == 201
    assert second.status_code == 409
    profile = client.get("/me/profile").json()
    assert profile["id"] == first.json()["profile_id"]

    override = next(iter(client.app.dependency_overrides.values()))
    generator = override()
    session = next(generator)
    try:
        stored = session.get(Profile, profile["id"])
        assert stored is not None
        assert stored.user_id == user_id
    finally:
        generator.close()


def test_duplicate_email_and_wrong_password_are_rejected(client) -> None:
    payload = {"name": "Pessoa", "email": "same@example.com", "password": "senha-segura-123"}
    assert client.post("/auth/register", json=payload).status_code == 201
    assert client.post("/auth/register", json=payload).status_code == 409
    assert client.post(
        "/auth/login",
        json={"email": payload["email"], "password": "senha-errada-123"},
    ).status_code == 401


def test_user_can_activate_local_plan_and_delete_entire_account(client) -> None:
    assert client.post(
        "/auth/register",
        json={"name": "Pessoa", "email": "delete@example.com", "password": "senha-segura-123"},
    ).status_code == 201
    assert client.post("/me/onboarding", json={"external_processing_notice_shown": True}).status_code == 201

    activated = client.post("/me/subscription/activate-local")
    assert activated.status_code == 200
    assert activated.json()["status"] == "ativa"

    assert client.delete("/me").status_code == 204
    assert client.get("/auth/me").status_code == 401
    assert client.post(
        "/auth/login",
        json={"email": "delete@example.com", "password": "senha-segura-123"},
    ).status_code == 401


def test_profile_routes_reject_another_user(client) -> None:
    client.app.state.allow_legacy_unowned_profiles = False
    try:
        client.post(
            "/auth/register",
            json={"name": "Primeira", "email": "first@example.com", "password": "senha-segura-123"},
        )
        profile_id = client.post(
            "/me/onboarding",
            json={"external_processing_notice_shown": True},
        ).json()["profile_id"]
        client.post("/auth/logout")
        assert client.get(f"/profiles/{profile_id}").status_code == 401

        client.post(
            "/auth/register",
            json={"name": "Segunda", "email": "second@example.com", "password": "senha-segura-123"},
        )
        assert client.get(f"/profiles/{profile_id}").status_code == 403
    finally:
        client.app.state.allow_legacy_unowned_profiles = True
