DEFAULT_SALARY_RATE = 40000
HOURS_PER_MONTH = 165
NET_FACTOR = 0.87

PASSENGER_CATEGORIES = {
    "WCHR": {"name": "Ромео", "category": 2},
    "WCHS": {"name": "Сиера", "category": 2},
    "WCHC": {"name": "Чарли", "category": 3},
    "DEAF": {"name": "Глухонемой", "category": 1},
    "BLND": {"name": "Слабовидящий", "category": 1},
    "DPNA": {"name": "С расстройствами интеллекта", "category": 1},
    "WCMP": {"name": "МП", "category": 3},
    "WCBD": {"name": "БД", "category": 3},
    "STCR": {"name": "Носилки", "category": 4},
}

FIXED_TASKS = {
    "Стойка регистрации": 211,
    "Бортаптечки": 211,
    "Груз 200": 6556,
    "Парковка, Привокзалка": 423,
}

HOURLY_TASKS = {
    "Сбор колясок": 423,
    "Помощь пассажирам": 423,
    "Отказ": 423,
    "Бригадирские задачи": 424,
}

FLIGHT_TYPES = {"domestic": "ВВЛ", "international": "МВЛ"}
STANDS = {"field": "Поле (амбулифт)", "bridge": "Телетрап"}

COEFFICIENTS = {
    ("domestic", "field"): {1: 1.5, 2: 1.6, 3: 1.7, 4: 1.8},
    ("domestic", "bridge"): {1: 1.4, 2: 1.5, 3: 1.6, 4: 1.7},
    ("international", "field"): {1: 1.7, 2: 1.8, 3: 1.9, 4: 2.0},
    ("international", "bridge"): {1: 1.6, 2: 1.7, 3: 1.8, 4: 1.9},
}


def flight_tariff(salary_rate: float, flight_type: str, stand: str, category: int) -> dict:
    if (flight_type, stand) not in COEFFICIENTS:
        raise ValueError(f"Неизвестная комбинация рейса: {flight_type}, {stand}")
    if category not in (1, 2, 3, 4):
        raise ValueError(f"Неизвестная категория: {category}")
    coefficient = COEFFICIENTS[(flight_type, stand)][category]
    return {
        "flight_type": flight_type,
        "stand": stand,
        "category": category,
        "coefficient": coefficient,
        "tariff": round(salary_rate / HOURS_PER_MONTH * coefficient),
    }


def hourly_task_cost(minutes: int, price_per_hour: float) -> float:
    if minutes < 0:
        raise ValueError("Минуты не могут быть отрицательными")
    return round(minutes / 60 * price_per_hour * 100) / 100


def net_amount(total: float) -> float:
    return round(total * NET_FACTOR, 2)
