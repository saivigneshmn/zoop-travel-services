# app/api/routes/flights.py
from fastapi import APIRouter, HTTPException
from app.api.routes.dtos import FlightSearchRequest
from app.integrations.realtime.flights import get_flights
from app.utils.city_mapper import get_iata_code
from typing import List, Dict, Any

flights_router = APIRouter(prefix="/flights", tags=["Flights"])

@flights_router.post("/search")
async def search_flights(request: FlightSearchRequest):
    """
    Search for flights via Duffel (Primary) or Amadeus (Fallback).
    Accepts city names (e.g., 'Toronto', 'Dubai') and converts to IATA codes.
    """
    # Convert city names to IATA codes
    origin_code = get_iata_code(request.origin)
    destination_code = get_iata_code(request.destination)
    
    results = await get_flights(origin_code, destination_code, request.date)
    if not results:
        return {"message": "No flights found", "offers": []}
    return {"offers": results}
