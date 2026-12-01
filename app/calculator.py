from datetime import datetime, timedelta

PRM_REQUEST_DEADLINE_HOURS = 48
MIN_ARRIVAL_BEFORE_MINUTES = 60

TRIP_TYPES = {
    "domestic": {
        "label": "Внутренний рейс",
        "checkin_opens": 120,
        "security": 60,
        "boarding": 40,
        "gate_close": 20,
        "base_arrival": 100,
    },
    "international": {
        "label": "Международный рейс",
        "checkin_opens": 150,
        "security": 75,
        "boarding": 50,
        "gate_close": 20,
        "base_arrival": 130,
    },
}

MOBILITY_CODES = {
    "WCHR": {
        "label": "Ромео: коляска, может проходить и подниматься по лестнице",
        "extra_minutes": 30,
    },
    "WCHS": {
        "label": "Сиера: коляска, не может подниматься по лестнице",
        "extra_minutes": 45,
    },
    "WCHC": {
        "label": "Чарли: коляска, нужна помощь вплоть до кресла в салоне",
        "extra_minutes": 60,
    },
    "BLND": {
        "label": "Слабовидящий пассажир",
        "extra_minutes": 30,
    },
    "DEAF": {
        "label": "Глухонемой пассажир",
        "extra_minutes": 15,
    },
    "DPNA": {
        "label": "Пассажир с расстройствами интеллекта",
        "extra_minutes": 40,
    },
    "WCMP": {
        "label": "МП: коляска, помощь с перемещением по аэропорту",
        "extra_minutes": 60,
    },
    "WCBD": {
        "label": "БД: коляска, помощь вплоть до борта воздушного судна",
        "extra_minutes": 60,
    },
    "STCR": {
        "label": "Носилки: перевозка на носилках",
        "extra_minutes": 75,
    },
}


def calculate_timeline(
    departure: datetime,
    trip_type: str,
    mobility_code: str,
) -> dict:
    if trip_type not in TRIP_TYPES:
        raise ValueError(f"Неизвестный тип рейса: {trip_type}")
    if mobility_code not in MOBILITY_CODES:
        raise ValueError(f"Неизвестный код мобильности: {mobility_code}")

    base = TRIP_TYPES[trip_type]
    extra = MOBILITY_CODES[mobility_code]["extra_minutes"]

    arrival_offset = max(
        base["base_arrival"] + extra,
        max(base["security"] + 20, MIN_ARRIVAL_BEFORE_MINUTES),
    )

    steps = [
        ("prm_request", "Подайте заявку на сопровождение PRM", PRM_REQUEST_DEADLINE_HOURS * 60, "не позднее"),
        ("checkin_opens", "Открывается регистрация на рейс", base["checkin_opens"], "начало"),
        ("arrive_airport", "Приезжайте в аэропорт, точка встречи PRM", arrival_offset, "рекомендуется"),
        ("security", "Пройдите предполётный досмотр", base["security"] + extra // 2, "к этому времени"),
        ("boarding", "Начало посадки на рейс", base["boarding"], "начало"),
        ("gate_close", "Посадка заканчивается", base["gate_close"], "не позднее"),
    ]

    timeline = []
    for key, title, offset, note in steps:
        timeline.append(
            {
                "key": key,
                "title": title,
                "note": note,
                "time": (departure - timedelta(minutes=offset)).isoformat(),
                "minutes_before_departure": offset,
            }
        )

    return {
        "departure_time": departure.isoformat(),
        "trip_type": trip_type,
        "trip_label": base["label"],
        "mobility_code": mobility_code,
        "mobility_label": MOBILITY_CODES[mobility_code]["label"],
        "recommended_arrival": (departure - timedelta(minutes=arrival_offset)).isoformat(),
        "recommended_arrival_minutes_before": arrival_offset,
        "timeline": timeline,
    }
