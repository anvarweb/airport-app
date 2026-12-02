from datetime import UTC, datetime

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.routers import calculator, payroll

app = FastAPI(
    title="PRM_Service",
    version="0.2.0",
    description="Сервис для маломобильных пассажиров (PRM): калькулятор рейсов и тарифы",
)

app.include_router(calculator.router)
app.include_router(payroll.router)


@app.get("/api/v1/health", tags=["health"])
def health() -> dict:
    return {"status": "ok", "service": "PRM_Service", "time": datetime.now(UTC).isoformat()}


app.mount("/", StaticFiles(directory="app/static", html=True), name="static")
