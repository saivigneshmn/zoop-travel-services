from functools import lru_cache
import logging
from geopy.geocoders import Nominatim
from typing import Optional, Tuple

logger = logging.getLogger("geocoding_util")

@lru_cache(maxsize=128)
def get_coordinates(location_str: str) -> Optional[Tuple[float, float]]:
    """
    Converts a location string (e.g., 'JFK Airport', 'Times Square') to (latitude, longitude)
    using the free OpenStreetMap Nominatim geocoder. Cached for performance.
    """
    if not location_str or len(location_str) < 3:
        return None
        
    try:
        # Senior Dev Note: Always use a descriptive user_agent for OSM policies
        geolocator = Nominatim(user_agent="zoop_ai_travel_assistant_production_v1")
        location = geolocator.geocode(location_str, timeout=10)
        if location:
            logger.info(f"Geocoded '{location_str}' to {location.latitude}, {location.longitude}")
            return (location.latitude, location.longitude)
        else:
            logger.warning(f"Could not geocode location: '{location_str}'")
            return None
    except Exception as e:
        logger.error(f"Geocoding error for '{location_str}': {e}")
        return None
