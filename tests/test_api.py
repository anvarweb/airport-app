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
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert body["recommended_arrival_minutes_before"] == 130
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


def test_prices_reference():
    res = client.get("/api/v1/prices")
    assert res.status_code == 200
    body = res.json()
    assert body["fixed_tasks"]["Груз 200"] == 6556
    assert body["hourly_tasks"]["Бригадирские задачи"] == 424
    assert "STCR" in body["passenger_categories"]


def test_payroll_ok():
    res = client.post(
        "/api/v1/payroll",
        json={
            "salary_rate": 40000,
            "flights": [{"flight_type": "domestic", "stand": "field", "passenger_codes": ["WCHR", "STCR"]}],
            "fixed_tasks": ["Стойка регистрации", "Груз 200"],
            "hourly_tasks": [{"task": "Сбор колясок", "minutes": 90}],
        },
    )
    assert res.status_code == 200
    body = res.json()
    tariffs = {f["passenger_code"]: f["tariff"] for f in body["flights"]}
    assert tariffs == {"WCHR": 388, "STCR": 436}
    assert body["total"] == 388 + 436 + 211 + 6556 + 634.5
    assert body["net"] == round(body["total"] * 0.87, 2)


def test_payroll_empty():
    res = client.post("/api/v1/payroll", json={})
    assert res.status_code == 200
    body = res.json()
    assert body["total"] == 0
    assert body["net"] == 0


def test_payroll_unknown_passenger():
    res = client.post(
        "/api/v1/payroll",
        json={"flights": [{"flight_type": "domestic", "stand": "field", "passenger_codes": ["XXXX"]}]},
    )
    assert res.status_code == 400


def test_index_served():
    res = client.get("/")
    assert res.status_code == 200
    assert "PRM_Service" in res.text


def test_manifest_served():
    res = client.get("/manifest.webmanifest")
    assert res.status_code == 200
    assert res.json()["short_name"] == "PRM_Service"
