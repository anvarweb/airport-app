from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"
    assert res.json()["service"] == "PRM_Service"


def test_calculate_ok():
    res = client.post(
        "/api/v1/calculate",
        json={
            "departure_time": "2025-07-01T12:00:00",
            "trip_type": "domestic",
            "mobility_code": "WCHR",
            "has_luggage": True,
            "online_checkin": False,
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert body["recommended_arrival_minutes_before"] == 145
    assert body["trip_label"] == "Внутренний рейс"
    assert len(body["timeline"]) == 6


def test_calculate_invalid_mobility_code():
    res = client.post(
        "/api/v1/calculate",
        json={
            "departure_time": "2025-07-01T12:00:00",
            "trip_type": "domestic",
            "mobility_code": "XXXX",
        },
    )
    assert res.status_code == 400


def test_calculate_invalid_payload():
    res = client.post("/api/v1/calculate", json={"trip_type": "domestic"})
    assert res.status_code == 422


def test_index_served():
    res = client.get("/")
    assert res.status_code == 200
    assert "PRM_Service" in res.text


def test_manifest_served():
    res = client.get("/manifest.webmanifest")
    assert res.status_code == 200
    assert res.json()["short_name"] == "PRM_Service"
