import httpx
from app.core.settings import settings

async def resolve_location(query: str) -> str:
    """
    Resolves a city name (e.g. 'Dubai') to an IATA code (e.g. 'DXB') using Duffel's Places API.
    Returns the code if found, else returns the original query.
    """
    if len(query) == 3 and query.isalpha():
        # Likely already an IATA code
        return query.upper()

    if not settings.DUFFEL_API_TOKEN:
        return query

    url = "https://api.duffel.com/places/suggestions"
    headers = {
        "Authorization": f"Bearer {settings.DUFFEL_API_TOKEN}",
        "Duffel-Version": "v2",
        "Accept": "application/json"
    }
    
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            # Duffel suggestions API
            response = await client.get(url, params={"query": query}, headers=headers)
            if response.status_code == 200:
                data = response.json().get("data", [])
                if data:
                    # Prefer the first city or airport result
                    # Data structure: [{'iata_code': 'DXB', 'name': 'Dubai International Airport', ...}]
                    return data[0].get("iata_code", query)
    except Exception:
        pass
    
    # Fallback: Return original query (maybe user entered a valid code?)
    return query
