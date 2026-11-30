from datetime import datetime

from pydantic import BaseModel, Field

from app.calculator import MOBILITY_CODES, TRIP_TYPES


class CalculateRequest(BaseModel):
    departure_time: datetime = Field(description="Время вылета рейса (локальное)")
    trip_type: str = Field(description=f"Тип рейса: {', '.join(TRIP_TYPES)}")
    mobility_code: str = Field(description=f"Код мобильности IATA: {', '.join(MOBILITY_CODES)}")
    has_luggage: bool = Field(default=False, description="Есть ли сдаваемый багаж")
    online_checkin: bool = Field(default=False, description="Онлайн-регистрация выполнена")


class TimelineStep(BaseModel):
    key: str
    title: str
    note: str
    time: datetime
    minutes_before_departure: int


class CalculateResponse(BaseModel):
    departure_time: datetime
    trip_type: str
    trip_label: str
    mobility_code: str
    mobility_label: str
    recommended_arrival: datetime
    recommended_arrival_minutes_before: int
    timeline: list[TimelineStep]
