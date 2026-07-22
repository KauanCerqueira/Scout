def test_panel_origin_can_preflight_profiles(client) -> None:
    response = client.options(
        "/profiles",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"


def test_panel_fallback_port_can_preflight_profiles(client) -> None:
    response = client.options(
        "/profiles",
        headers={
            "Origin": "http://localhost:3001",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:3001"


def test_unknown_origin_is_not_allowed(client) -> None:
    response = client.options(
        "/profiles",
        headers={
            "Origin": "http://example.com",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.status_code == 400
