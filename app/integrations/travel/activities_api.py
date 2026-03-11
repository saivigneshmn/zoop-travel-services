# app/integrations/travel/activities_api.py
# Activities/Tours API integration (Viator or similar).

import httpx
import logging
from typing import Any, List
from app.core.settings import settings
from app.utils.geocoding import get_coordinates
from app.integrations.realtime.amadeus_client import search_amadeus_activities

logger = logging.getLogger("activities_module")
logging.basicConfig(level=logging.INFO)



async def get_activities(
    destination_name: str,
    start_date: str,
    end_date: str,
    limit: int = 50
) -> List[Any]:
    """
    Fetch activity options from Amadeus using coordinate-based search.

    Args:
        destination_name (str): Destination name (e.g., "Riyadh", "AlUla").
        start_date (str): Start date in YYYY-MM-DD format.
        end_date (str): End date in YYYY-MM-DD format.
        limit (int): Max number of activities (enforced to 1-100).

    Returns:
        List[Any]: A list of activity data.
    """
    limit = min(max(limit, 1), 100)

    # 1. Geocode the destination name
    coords = get_coordinates(destination_name)
    if not coords:
        logger.warning(f"[Activities] Could not geocode {destination_name}. Cannot search activities.")
        return []

    lat, lng = coords
    
    # 2. Search using Amadeus Activities API
    logger.info(f"[Activities] Searching activities for {destination_name} at {lat}, {lng}")
    activities = await search_amadeus_activities(lat, lng, radius=50)

    # Apply limit
    if activities:
        activities = activities[:limit]
        logger.info(f"[Activities] Found {len(activities)} activities for {destination_name}")
        return activities

    logger.warning(f"[Activities] No activities found for {destination_name} via Amadeus.")
    return []
