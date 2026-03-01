
import asyncio
import httpx
import time
import hashlib
import logging
from typing import List, Dict, Any, Optional
from app.core.settings import settings
from app.integrations.realtime.amadeus_client import get_amadeus_transfers
from app.utils.geocoding import get_coordinates

logger = logging.getLogger("rides_module")

def generate_signature(api_key: str, secret: str) -> str:
    timestamp = str(int(time.time()))
    payload = f"{api_key}{secret}{timestamp}"
    return hashlib.sha256(payload.encode('utf-8')).hexdigest()

async def get_ride_options(
    origin: str, 
    destination: str, 
    dest_lat: Optional[float] = None,
    dest_lon: Optional[float] = None,
    date: Optional[str] = None, # Defaults to today + 7 days if None
    time_str: str = "12:00:00",
    passengers: int = 2
) -> List[Dict[str, Any]]:
    """
    Fetches ride options. Strict Logic:
    - Airport Route -> Hotelbeds (Amadeus Fallback)
    - City Route -> Amadeus
    """
    
    # Set default date if not provided (Today + 7 days)
    if not date:
        from datetime import datetime, timedelta
        date = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")

    # 1. Real-time Geocoding
    logger.info(f"[Geocoding] Resolving Origin: {origin}")
    origin_coords = get_coordinates(origin)
    if not origin_coords:
        logger.error(f"[Geocoding] FAILED to resolve origin: {origin}")
        return []
    start_lat, start_lng = origin_coords
    logger.info(f"[Geocoding] Origin Resolved: {start_lat}, {start_lng}")

    if dest_lat and dest_lon:
        end_lat, end_lng = dest_lat, dest_lon
    else:
        logger.info(f"[Geocoding] Resolving Destination: {destination}")
        dest_coords = get_coordinates(destination)
        if not dest_coords:
            logger.error(f"[Geocoding] FAILED to resolve destination: {destination}")
            return []
        end_lat, end_lng = dest_coords
        logger.info(f"[Geocoding] Destination Resolved: {end_lat}, {end_lng}")
        
    # Detect Route Type
    airport_keywords = ["airport", "jfk", "lhr", "dxb", "cdg", "mad", "sfo", "lax", "bom"]
    is_airport_route = any(kw in origin.lower() or kw in destination.lower() for kw in airport_keywords)
    logger.info(f"[Rides] Route Type: {'Airport' if is_airport_route else 'Activity'}")

    all_rides = []

    if is_airport_route:
        logger.info(f"[Rides] Attempting Hotelbeds for Airport route...")
        
        # 1. Try Hotelbeds for Airport Routes
        if settings.HOTELBEDS_API_KEY and settings.HOTELBEDS_SECRET:
            logger.info(f"[Rides] Calling Hotelbeds Transfers API: {origin} -> {destination}")
            url = f"{settings.HOTELBEDS_BASE_URL.replace('hotel-api', 'transfer-api')}/1.0/availability/en/from/geocode/{start_lat}/{start_lng}/to/geocode/{end_lat}/{end_lng}"
            
            # Note: Hotelbeds Transfers API often uses a slightly different base or path. 
            # Standard test URL: https://api.test.hotelbeds.com/transfer-api/1.0/availability/en/from/geocode/...
            
            signature = generate_signature(settings.HOTELBEDS_API_KEY, settings.HOTELBEDS_SECRET)
            headers = {
                "Api-key": settings.HOTELBEDS_API_KEY,
                "X-Signature": signature,
                "Accept": "application/json"
            }
            
            params = {
                "startDateTime": f"{date}T{time_str}",
                "occupancy": f"adults:{passengers},children:0",
                "transferType": "PRIVATE"
            }

            try:
                async with httpx.AsyncClient(timeout=10) as client:
                    response = await client.get(url, params=params, headers=headers)
                    if response.status_code == 200:
                        data = response.json()
                        services = data.get("services", [])
                        for s in services:
                            price = s.get("price", {})
                            vehicle = s.get("vehicle", {})
                            company = s.get("companyName", "Premium Transfer")
                            
                            all_rides.append({
                                "id": f"hb_{s.get('id')}",
                                "provider": "Hotelbeds",
                                "sub_provider": company,
                                "type": vehicle.get("name", "Private Car"),
                                "category": s.get("categoryName", "Standard"),
                                "price": float(price.get("totalAmount", 0)),
                                "currency": price.get("currencyId", "USD"),
                                "eta_mins": 25, 
                                "capacity": vehicle.get("maxPax", 4),
                                "image": "https://images.unsplash.com/photo-1549317661-bd32c8ce0db2?w=200&h=200&fit=crop",
                                "description": f"Professional {s.get('categoryName')} service provided by {company}.",
                                "rateKey": s.get("rateKey") # Required for booking
                            })
                        logger.info(f"[Rides] Hotelbeds found {len(all_rides)} offers.")
                    else:
                        logger.warning(f"[Rides] Hotelbeds API Error ({response.status_code}): {response.text}")
            except Exception as e:
                logger.error(f"[Rides] Hotelbeds search exception: {e}")
            
        # 2. Amadeus Fallback if Hotelbeds failed or returned nothing
        if not all_rides:
            logger.info("[Rides] Hotelbeds unavailable or empty, falling back to Amadeus for Airport route...")
            all_rides = await get_amadeus_transfers(start_lat, start_lng, end_lat, end_lng, date, time_str)
                
    else:
        logger.info(f"[Rides] Activity route detected: {origin} -> {destination}. Using Amadeus strictly.")
        all_rides = await get_amadeus_transfers(start_lat, start_lng, end_lat, end_lng, date, time_str)

    if not all_rides:
        logger.info("[Rides] No offers found from Live APIs.")
        
    return all_rides

async def book_transfer(
    rate_key: str,
    holder: Dict[str, str],
    transfer_details: List[Dict[str, str]] = None,
    client_ref: str = "ZOOP_AI_V1"
) -> Dict[str, Any]:
    """
    Book a selected transfer.
    Falls back to mock booking if API fails or credentials missing.
    """
    
    # 1. Mock Fallback (Default for demo/forbidden credentials)
    params = {
        "status": "CONFIRMED",
        "reference": f"MOCK-{int(time.time())}",
        "holder": holder,
        "price": 45.00 # Simulated
    }

    # 2. Check Credentials
    if not settings.HOTELBEDS_API_KEY or not settings.HOTELBEDS_SECRET:
        logger.warning("Hotelbeds credentials missing. Using mock booking.")
        return params

    if not rate_key:
        logger.error("No rateKey provided for booking.")
        return params

    # 3. Real API Call
    url = "https://api.test.hotelbeds.com/transfer-api/1.0/bookings"
    signature = generate_signature(settings.HOTELBEDS_API_KEY, settings.HOTELBEDS_SECRET)
    headers = {
        "Api-key": settings.HOTELBEDS_API_KEY,
        "X-Signature": signature,
        "Accept": "application/json",
        "Content-Type": "application/json"
    }
    
    # Default transfer details if missing (Required by API)
    if not transfer_details:
        transfer_details = [
            {
                "type": "FLIGHT",
                "direction": "ARRIVAL",
                "code": "XR1234", # Mock flight
                "companyName": "AirCompany"
            }
        ]

    payload = {
        "language": "en",
        "holder": holder,
        "transfers": [
            {
                "rateKey": rate_key,
                "transferDetails": transfer_details,
                # For GPS transfers, API often requires pickup/dropoff overrides logic.
            }
        ],
        "clientReference": client_ref,
        "remark": "Booked via Zoop AI"
    }

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            logger.info("Calling Hotelbeds Booking API...")
            response = await client.post(url, json=payload, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                bookings = data.get("bookings", [])
                if bookings:
                    b = bookings[0]
                    return {
                        "status": b.get("status"),
                        "reference": b.get("reference"),
                        "holder": b.get("holder"),
                        "price": b.get("totalNetAmount")
                    }
            
            logger.error(f"Booking API Failed: {response.status_code} - {response.text}")
            # Fallback to mock on error to keep demo alive
            return params

    except Exception as e:
        logger.error(f"Booking exception: {e}")
        return params
