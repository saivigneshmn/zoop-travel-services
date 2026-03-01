# app/core/schemas.py
# Shared Pydantic schemas for the application.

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
