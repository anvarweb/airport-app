from fastapi import APIRouter, HTTPException

from app.payroll_schemas import (
    FixedTaskResult,
    FlightTariff,
    HourlyTaskResult,
    PayrollRequest,
    PayrollResponse,
)
from app.prices import (
    COEFFICIENTS,
    FIXED_TASKS,
    FLIGHT_TYPES,
    HOURLY_TASKS,
    PASSENGER_CATEGORIES,
    STANDS,
    flight_tariff,
    hourly_task_cost,
    net_amount,
)

router = APIRouter(prefix="/api/v1", tags=["payroll"])


@router.get("/prices")
def prices() -> dict:
    return {
        "passenger_categories": PASSENGER_CATEGORIES,
        "fixed_tasks": FIXED_TASKS,
        "hourly_tasks": HOURLY_TASKS,
        "flight_types": FLIGHT_TYPES,
        "stands": STANDS,
        "coefficients": {
            f"{FLIGHT_TYPES[ft]} / {STANDS[st]}": coeff
            for (ft, st), coeff in COEFFICIENTS.items()
        },
        "formulas": {
            "flight": "round(ставка / 165 × коэффициент)",
            "hourly_task": "round((минуты / 60) × цена_за_час × 100) / 100",
            "net": "сумма × 0.87 (−13%)",
            "refusal": "100% тарифа рейса",
        },
    }


@router.post("/payroll", response_model=PayrollResponse)
def payroll(payload: PayrollRequest) -> PayrollResponse:
    flights: list[FlightTariff] = []
    fixed: list[FixedTaskResult] = []
    hourly: list[HourlyTaskResult] = []

    for item in payload.flights:
        for code in item.passenger_codes:
            info = PASSENGER_CATEGORIES.get(code)
            if info is None:
                raise HTTPException(status_code=400, detail=f"Неизвестный код пассажира: {code}")
            try:
                tariff = flight_tariff(payload.salary_rate, item.flight_type, item.stand, info["category"])
            except ValueError as exc:
                raise HTTPException(status_code=400, detail=str(exc)) from exc
            flights.append(
                FlightTariff(
                    flight_type=item.flight_type,
                    flight_label=FLIGHT_TYPES[item.flight_type],
                    stand=item.stand,
                    stand_label=STANDS[item.stand],
                    passenger_code=code,
                    passenger_name=info["name"],
                    category=info["category"],
                    coefficient=tariff["coefficient"],
                    tariff=tariff["tariff"],
                )
            )

    for task in payload.fixed_tasks:
        if task not in FIXED_TASKS:
            raise HTTPException(status_code=400, detail=f"Неизвестная фиксированная задача: {task}")
        fixed.append(FixedTaskResult(task=task, price=FIXED_TASKS[task]))

    for item in payload.hourly_tasks:
        if item.task not in HOURLY_TASKS:
            raise HTTPException(status_code=400, detail=f"Неизвестная временная задача: {item.task}")
        hourly.append(
            HourlyTaskResult(
                task=item.task,
                minutes=item.minutes,
                price_per_hour=HOURLY_TASKS[item.task],
                cost=hourly_task_cost(item.minutes, HOURLY_TASKS[item.task]),
            )
        )

    total = sum(f.tariff for f in flights) + sum(f.price for f in fixed) + sum(h.cost for h in hourly)
    return PayrollResponse(
        flights=flights,
        fixed_tasks=fixed,
        hourly_tasks=hourly,
        total=round(total, 2),
        net=net_amount(total),
    )
