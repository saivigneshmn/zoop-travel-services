from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import List, Optional
from app.integrations.realtime.flights import get_flights
from app.integrations.realtime.hotels import get_hotels

router = APIRouter(prefix="/search", tags=["Search"])

class FlightSearchRequest(BaseModel):
    origin: str = "BOM"
    destination: str = "DXB"
    date: str = "2026-03-15"

class HotelSearchRequest(BaseModel):
    destination: str = "Dubai"
    check_in: str = "2026-03-15"
    check_out: str = "2026-03-16"
    guests: int = 2

@router.post("/flights")
async def search_flights(request: FlightSearchRequest):
    """
    Search for flights directly (bypassing AI).
    """
    try:
        results = await get_flights(request.origin, request.destination, request.date)
        return {"count": len(results), "offers": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/hotels")
async def search_hotels(request: HotelSearchRequest):
    """
    Search for hotels directly (bypassing AI).
    """
    try:
        results = await get_hotels(
            request.destination, 
            request.check_in, 
            request.check_out, 
            request.guests
        )
        return {"count": len(results), "hotels": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
