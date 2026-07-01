import os

import httpx


def test_get_status_returns_database_information() -> None:
    api_url = os.getenv("API_URL", "http://localhost:8000")
    response = httpx.get(f"{api_url}/api/v1/status")

    assert response.status_code == 200
    body = response.json()
    assert body["update_at"]

    database = body["dependencies"]["database"]
    assert database["status"] == "healthy"
    assert isinstance(database["database_version"], str)
    assert database["database_version"]
    assert database["max_connections"] > 0
    assert database["open_connections"] > 0


def test_status_rejects_unsupported_methods() -> None:
    api_url = os.getenv("API_URL", "http://localhost:8000")
    response = httpx.post(f"{api_url}/api/v1/status")

    assert response.status_code == 405
    assert response.headers["allow"] == "GET"
    assert response.json() == {"error": "Method not allowed"}
