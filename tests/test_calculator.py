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


def test_international_wchc_needs_more_time():
    domestic = calculate_timeline(DEPARTURE, "domestic", "WCHC")
    international = calculate_timeline(DEPARTURE, "international", "WCHC")
    assert international["recommended_arrival_minutes_before"] == 190
    assert (
        international["recommended_arrival_minutes_before"]
        > domestic["recommended_arrival_minutes_before"]
    )


def test_more_assistance_needs_more_time():
    deaf = calculate_timeline(DEPARTURE, "domestic", "DEAF")
    wchc = calculate_timeline(DEPARTURE, "domestic", "WCHC")
    assert (
        wchc["recommended_arrival_minutes_before"]
        > deaf["recommended_arrival_minutes_before"]
    )


def test_arrival_never_below_minimum():
    result = calculate_timeline(DEPARTURE, "domestic", "DEAF")
    assert result["recommended_arrival_minutes_before"] >= 60


def test_unknown_trip_type_raises():
    with pytest.raises(ValueError):
        calculate_timeline(DEPARTURE, "space", "WCHR")


def test_unknown_mobility_code_raises():
    with pytest.raises(ValueError):
        calculate_timeline(DEPARTURE, "domestic", "XXXX")
