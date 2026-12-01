import pytest

from app.prices import (
    COEFFICIENTS,
    DEFAULT_SALARY_RATE,
    PASSENGER_CATEGORIES,
    flight_tariff,
    hourly_task_cost,
    net_amount,
)


def test_flight_tariff_formula():
    tariff = flight_tariff(40000, "domestic", "field", 2)
    assert tariff["coefficient"] == 1.6
    assert tariff["tariff"] == round(40000 / 165 * 1.6)
    assert tariff["tariff"] == 388


def test_international_field_top_coefficient():
    tariff = flight_tariff(DEFAULT_SALARY_RATE, "international", "field", 4)
    assert tariff["coefficient"] == 2.0
    assert tariff["tariff"] == round(40000 / 165 * 2.0)


def test_categories_from_price_data():
    assert PASSENGER_CATEGORIES["WCHR"]["name"] == "Ромео"
    assert PASSENGER_CATEGORIES["WCHR"]["category"] == 2
    assert PASSENGER_CATEGORIES["STCR"]["category"] == 4
    assert PASSENGER_CATEGORIES["DEAF"]["category"] == 1


def test_coefficients_table_matches_spec():
    assert COEFFICIENTS[("domestic", "field")] == {1: 1.5, 2: 1.6, 3: 1.7, 4: 1.8}
    assert COEFFICIENTS[("domestic", "bridge")] == {1: 1.4, 2: 1.5, 3: 1.6, 4: 1.7}
    assert COEFFICIENTS[("international", "field")] == {1: 1.7, 2: 1.8, 3: 1.9, 4: 2.0}
    assert COEFFICIENTS[("international", "bridge")] == {1: 1.6, 2: 1.7, 3: 1.8, 4: 1.9}


def test_hourly_task_cost():
    assert hourly_task_cost(90, 423) == 634.5
    assert hourly_task_cost(60, 424) == 424.0
    assert hourly_task_cost(0, 423) == 0.0


def test_net_amount_deducts_13_percent():
    assert net_amount(100) == 87.0
    assert net_amount(8225.5) == 7156.19


def test_unknown_combination_raises():
    with pytest.raises(ValueError):
        flight_tariff(40000, "space", "field", 1)
    with pytest.raises(ValueError):
        flight_tariff(40000, "domestic", "field", 9)
