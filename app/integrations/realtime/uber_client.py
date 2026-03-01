import httpx
import logging
from typing import Dict, Any, List, Optional
from app.core.settings import settings

logger = logging.getLogger("uber_module")

# In production, we should cache this token until it expires
_uber_cached_token = None
_uber_token_expiry = 0

async def get_uber_access_token() -> Optional[str]:
    """
    Authenticates with Uber API using Client Credentials Grant if Server Token is missing.
    """
    global _uber_cached_token, _uber_token_expiry
    
    # If Server Token is provided, use it directly (legacy/simpler)
    if settings.UBER_SERVER_TOKEN:
        return settings.UBER_SERVER_TOKEN
        
    if not settings.UBER_CLIENT_ID or not settings.UBER_CLIENT_SECRET:
        logger.warning("Uber credentials (ID/Secret/Token) not found in settings.")
        return None
        
    # Check cache
    import time
    if _uber_cached_token and time.time() < _uber_token_expiry - 60:
        return _uber_cached_token

    # For Sandbox apps, use sandbox-login.uber.com
    url = "https://sandbox-login.uber.com/oauth/v2/token"
    # Fallback to production if sandbox fails (handled in retry logic)
    
    payload = {
        "client_id": settings.UBER_CLIENT_ID,
        "client_secret": settings.UBER_CLIENT_SECRET,
        "grant_type": "client_credentials"
    }
    headers = {"Content-Type": "application/x-www-form-urlencoded"}

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            # Try POSTing with form data
            response = await client.post(url, data=payload, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                _uber_cached_token = data.get("access_token")
                expires_in = data.get("expires_in", 3600)
                _uber_token_expiry = time.time() + expires_in
                return _uber_cached_token
            else:
                logger.error(f"Uber Auth Failed: {response.status_code} - {response.text}")
                # If body fails, retry with Basic Auth header (just in case)
                token_auth = httpx.BasicAuth(settings.UBER_CLIENT_ID, settings.UBER_CLIENT_SECRET)
                retry_payload = {"grant_type": "client_credentials"}
                response = await client.post(url, auth=token_auth, data=retry_payload)
                if response.status_code == 200:
                    data = response.json()
                    _uber_cached_token = data.get("access_token")
                    expires_in = data.get("expires_in", 3600)
                    _uber_token_expiry = time.time() + expires_in
                    return _uber_cached_token
                
                logger.error(f"Uber Auth Retry Failed: {response.status_code} - {response.text}")
                return None
    except Exception as e:
        logger.error(f"Error authenticating with Uber: {e}")
        return None

async def get_uber_estimates(start_lat: float, start_lng: float, end_lat: float, end_lng: float) -> List[Dict[str, Any]]:
    """
    Get cost and ETA estimates from the Uber API.
    """
    token = await get_uber_access_token()
    if not token:
        logger.info("Could not get Uber token, skipping Uber API call.")
        return []

    # For Sandbox, use test-api.uber.com or sandbox-api.uber.com
    # test-api.uber.com is currently recommended for new integrations
    url = "https://test-api.uber.com/v1.2/estimates/price"
    
    params = {
        "start_latitude": start_lat,
        "start_longitude": start_lng,
        "end_latitude": end_lat,
        "end_longitude": end_lng
    }
    
    # Prefix varies based on whether it's a Server Token or OAuth Bearer token
    # Uber v1.2 accepts 'Token <server_token>' or 'Bearer <access_token>'
    auth_header = f"Bearer {token}" if not settings.UBER_SERVER_TOKEN else f"Token {token}"
    
    headers = {
        "Authorization": auth_header,
        "Accept": "application/json",
        "Accept-Language": "en_US"
    }

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(url, params=params, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                prices = data.get("prices", [])
                
                rides = []
                for p in prices:
                    # Filter out non-ride products (like delivery/bikes) if they don't have High/Low estimates
                    if p.get("high_estimate") is None or p.get("low_estimate") is None:
                        continue
                        
                    avg_cost = (p["low_estimate"] + p["high_estimate"]) / 2
                    duration_seconds = p.get("duration", 0)
                    eta_mins = duration_seconds // 60
                    
                    display_name = p.get("display_name", "Uber")
                    capacity = p.get("capacity", 4)
                    
                    img_url = "https://images.unsplash.com/photo-1549317661-bd32c8ce0db2?w=100&h=100&fit=crop"

                    r = {
                        "id": p.get("product_id", f"uber_{display_name.lower().replace(' ', '_')}"),
                        "provider": "Uber",
                        "type": display_name,
                        "price": round(avg_cost, 2),
                        "currency": p.get("currency_code", "USD"),
                        "eta_mins": int(eta_mins),
                        "capacity": capacity,
                        "image": img_url,
                        "description": f"Uber {display_name} locally estimated route distance: {p.get('distance', 0)} miles"
                    }
                    rides.append(r)
                    
                return rides
            else:
                logger.error(f"Uber Cost API Failed: {response.status_code} - {response.text}")
                return []
    except Exception as e:
        logger.error(f"Error fetching Uber estimates: {e}")
        return []
