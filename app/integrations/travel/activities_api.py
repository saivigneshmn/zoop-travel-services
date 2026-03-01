# app/integrations/travel/activities_api.py
# Activities/Tours API integration (Viator or similar).

import httpx
import logging
from typing import Any, List
from app.core.settings import settings

logger = logging.getLogger("activities_module")
logging.basicConfig(level=logging.INFO)



async def get_activities(
    destination_id: str,
    start_date: str,
    end_date: str,
    limit: int = 50
) -> List[Any]:
    """
    Fetch activity options from Viator or a sandbox/mock provider.

    Args:
        destination_id (str): Destination ID (sandbox or production).
        start_date (str): Start date in YYYY-MM-DD format.
        end_date (str): End date in YYYY-MM-DD format.
        limit (int): Max number of activities (enforced to 1-100).

    Returns:
        List[Any]: A list of activity data (raw API response or mock data).
    """
    # Enforce sane limit boundaries
    limit = min(max(limit, 1), 100)

    url = f"{settings.ACTIVITIES_BASE_URL}/activities"
    params = {
        "destinationId": destination_id,
        "startDate": start_date,
        "endDate": end_date,
        "limit": limit,
    }

    try:
        async with httpx.AsyncClient(timeout=settings.HTTP_TIMEOUT) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()

            # Parse JSON safely
            try:
                data = await response.json()
            except TypeError:
                data = response.json()

            # Normalize into a list
            if isinstance(data, list):
                activities = data[:limit]
            elif isinstance(data, dict):
                if "data" in data and isinstance(data["data"], list):
                    activities = data["data"][:limit]
                elif "activities" in data and isinstance(data["activities"], list):
                    activities = data["activities"][:limit]
                else:
                    activities = [data]
            else:
                activities = [data]

            logger.info(f"[Activities] Fetched {len(activities)} offers for destination {destination_id}")
            return activities

    except httpx.RequestError as e:
        logger.error(f"[Activities] Request error: {e}")
    except httpx.HTTPStatusError as e:
        logger.error(f"[Activities] HTTP status {e.response.status_code}: {e.response.text}")
    except Exception as e:
        logger.error(f"[Activities] Unexpected error: {e}")

    return []
