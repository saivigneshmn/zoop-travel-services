# app/api/routes/hotels.py
from fastapi import APIRouter, HTTPException
from app.api.routes.dtos import HotelSearchRequest
from app.integrations.realtime.hotels import get_hotels
from app.utils.city_mapper import get_hotelbeds_code
from typing import List, Dict, Any

hotels_router = APIRouter(prefix="/hotels", tags=["Hotels"])

@hotels_router.post("/search")
async def search_hotels(request: HotelSearchRequest):
    """Search for hotels.
    
    Accepts city names (e.g., 'Paris', 'Dubai') and converts to destination codes.
    This route must never 502 due to provider/integration failures.
    The integration layer returns mock hotels if live providers are unavailable.
    """
    try:
        # Convert city name to Hotelbeds destination code
        destination_code = get_hotelbeds_code(request.destination)
        
        results = await get_hotels(
            destination_code, request.check_in, request.check_out, request.guests
        )
        return {"hotels": results or []}
    except Exception:
        # Absolute safety-net to prevent Render 502 from uncaught exceptions.
        # Return a normal-shaped response instead of raising.
        return {"hotels": []}
