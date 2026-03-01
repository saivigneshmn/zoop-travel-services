# app/api/routes/trips.py
# REST API endpoints for trip management (health check and confirmation).

from fastapi import APIRouter
from app.api.routes.dtos import BookingSummary

trips_router = APIRouter(prefix="/trips", tags=["Trips"])


@trips_router.get("/health")
async def trips_health():
    """
    Simple health check for the Trips module.
    """
    return {"status": "trips router active"}


@trips_router.post("/confirm", response_model=BookingSummary)
async def confirm_trip(summary: BookingSummary):
    """
    Optional REST endpoint to confirm/store a trip.

    - Receives a BookingSummary containing flight, hotel, and activities.
    - Designed for extensibility; primary flow is WebSocket-based.
    """
    return summary
