from datetime import datetime

import pytest

from app.calculator import calculate_timeline

DEPARTURE = datetime(2025, 7, 1, 12, 0)


def test_domestic_wchr_timeline():
    result = calculate_timeline(DEPARTURE, "domestic", "WCHR")
    assert result["recommended_arrival_minutes_before"] == 130
    assert result["timeline"][0]["key"] == "prm_request"
    assert result["timeline"][0]["time"] == "2025-06-29T12:00:00"
    assert result["timeline"][2]["time"] == "2025-07-01T09:50:00"
    assert len(result["timeline"]) == 6


def test_international_with_luggage_adds_time():
    result = calculate_timeline(DEPARTURE, "international", "WCHC", has_luggage=True)
    assert result["recommended_arrival_minutes_before"] == 130 + 60 + 15


def test_online_checkin_reduces_time():
    plain = calculate_timeline(DEPARTURE, "domestic", "DEAF")
    online = calculate_timeline(DEPARTURE, "domestic", "DEAF", online_checkin=True)
    assert (
        plain["recommended_arrival_minutes_before"]
        - online["recommended_arrival_minutes_before"]
        == 15
    )


def test_arrival_never_below_minimum():
    result = calculate_timeline(DEPARTURE, "domestic", "DEAF", online_checkin=True)
    assert result["recommended_arrival_minutes_before"] >= 60


def test_unknown_trip_type_raises():
    with pytest.raises(ValueError):
        calculate_timeline(DEPARTURE, "space", "WCHR")


def test_unknown_mobility_code_raises():
    with pytest.raises(ValueError):
        calculate_timeline(DEPARTURE, "domestic", "XXXX")
