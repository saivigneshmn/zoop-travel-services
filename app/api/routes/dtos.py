# app/api/routes/dtos.py

from pydantic import BaseModel
from typing import List, Optional, Dict, Any


class BookingSummary(BaseModel):
    """
    Standardized summary of a user's trip booking.
    Supports flights, hotels, and activities equally.
    """
    destination: Optional[str] = None
    flight: Optional[Dict[str, Any]] = None
    hotel: Optional[Dict[str, Any]] = None
    activities: List[Dict[str, Any]] = []

class FlightSearchRequest(BaseModel):
    origin: str # IATA Code
    destination: str # IATA Code
    date: str # YYYY-MM-DD

class HotelSearchRequest(BaseModel):
    destination: str # City Name or IATA Code
    check_in: str # YYYY-MM-DD
    check_out: str # YYYY-MM-DD
    guests: int = 2

class RideSearchRequest(BaseModel):
    origin: str 
    destination: str 
    date: Optional[str] = None 
    time: Optional[str] = None 
    passengers: int = 2
