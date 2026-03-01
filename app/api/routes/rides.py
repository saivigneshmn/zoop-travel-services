# app/api/routes/rides.py
from fastapi import APIRouter, HTTPException
from app.api.routes.dtos import RideSearchRequest
from app.integrations.realtime.rides import get_ride_options
from typing import List, Dict, Any

rides_router = APIRouter(prefix="/rides", tags=["Rides"])

@rides_router.post("/search")
async def search_rides(request: RideSearchRequest):
    """
    Search for ride/transfer options via Amadeus.
    """
    results = await get_ride_options(
        request.origin, 
        request.destination, 
        date=request.date, 
        time_str=request.time,
        passengers=request.passengers
    )
    if not results:
        return {"message": "No ride options found", "rides": []}
    return {"rides": results}
