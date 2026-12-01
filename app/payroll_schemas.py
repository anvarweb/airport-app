from pydantic import BaseModel, Field

from app.prices import DEFAULT_SALARY_RATE, FIXED_TASKS, HOURLY_TASKS


class FlightItem(BaseModel):
    flight_type: str = Field(description="Тип рейса: domestic (ВВЛ) или international (МВЛ)")
    stand: str = Field(description="Стоянка: field (поле/амбулифт) или bridge (телетрап)")
    passenger_codes: list[str] = Field(description="Коды пассажиров из справочника PRM")


class HourlyItem(BaseModel):
    task: str = Field(description=f"Временная задача: {', '.join(HOURLY_TASKS)}")
    minutes: int = Field(ge=0, description="Длительность в минутах")


class PayrollRequest(BaseModel):
    salary_rate: float = Field(default=DEFAULT_SALARY_RATE, gt=0, description="Месячная ставка агента, ₽")
    flights: list[FlightItem] = Field(default_factory=list)
    fixed_tasks: list[str] = Field(default_factory=list, description=f"Фиксированные задачи: {', '.join(FIXED_TASKS)}")
    hourly_tasks: list[HourlyItem] = Field(default_factory=list)


class FlightTariff(BaseModel):
    flight_type: str
    flight_label: str
    stand: str
    stand_label: str
    passenger_code: str
    passenger_name: str
    category: int
    coefficient: float
    tariff: int


class FixedTaskResult(BaseModel):
    task: str
    price: float


class HourlyTaskResult(BaseModel):
    task: str
    minutes: int
    price_per_hour: float
    cost: float


class PayrollResponse(BaseModel):
    flights: list[FlightTariff]
    fixed_tasks: list[FixedTaskResult]
    hourly_tasks: list[HourlyTaskResult]
    total: float
    net: float
