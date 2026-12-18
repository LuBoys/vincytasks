import pytest


@pytest.mark.parametrize("route", ["/", "/health", "/tasks", "/tasks/999999"])
def test_en_tetes_securite(client, route):
    response = client.get(route)
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert "default-src 'none'" in response.headers["Content-Security-Policy"]
    assert response.headers["Cache-Control"] == "no-store"
