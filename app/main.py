from datetime import UTC, datetime

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.routers import calculator

app = FastAPI(
    title="PRM_Service",
    version="0.1.0",
    description="Калькулятор рейсов для маломобильных пассажиров (PRM)",
)

app.include_router(calculator.router)


@app.get("/api/v1/health", tags=["health"])
def health() -> dict:
    return {"status": "ok", "service": "PRM_Service", "time": datetime.now(UTC).isoformat()}


app.mount("/", StaticFiles(directory="app/static", html=True), name="static")
