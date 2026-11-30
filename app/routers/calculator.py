from fastapi import APIRouter, HTTPException

from app.calculator import calculate_timeline
from app.schemas import CalculateRequest, CalculateResponse

router = APIRouter(prefix="/api/v1", tags=["calculator"])


@router.post("/calculate", response_model=CalculateResponse)
def calculate(payload: CalculateRequest) -> CalculateResponse:
    try:
        result = calculate_timeline(
            departure=payload.departure_time,
            trip_type=payload.trip_type,
            mobility_code=payload.mobility_code,
            has_luggage=payload.has_luggage,
            online_checkin=payload.online_checkin,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return CalculateResponse(**result)
