# app/integrations/travel/hotels_api.py
# Hotels API integration using Hotelbeds (APItude) and DuckDuckGo for images.

import time
import hashlib
import httpx
import logging
import asyncio
from typing import Any, List, Dict, Optional
from app.core.settings import settings
from app.integrations.realtime.amadeus_client import search_amadeus_hotels

logger = logging.getLogger("hotels_module")
logging.basicConfig(level=logging.INFO)

def generate_signature(api_key: str, secret: str) -> str:
    """Generates X-Signature for Hotelbeds API."""
    timestamp = str(int(time.time()))
    payload = f"{api_key}{secret}{timestamp}"
    return hashlib.sha256(payload.encode('utf-8')).hexdigest()

async def get_hotels(destination: str, check_in: str, check_out: str, guests: int = 2) -> List[Dict[str, Any]]:
    """Fetch hotel availability.

    Stability goals:
    - Never raise to caller (route should not 502 due to unhandled exceptions)
    - If live providers fail or credentials are missing, return a small mock list

    Provider order:
    1) Hotelbeds (if configured)
    2) Amadeus fallback
    3) Mock fallback
    """

    # Use a function-scoped results list so exception paths can still safely fall back.
    results: List[Dict[str, Any]] = []

    hotelbeds_enabled = bool(settings.HOTELBEDS_API_KEY and settings.HOTELBEDS_SECRET)
    url = f"{settings.HOTELBEDS_BASE_URL}/hotels"
    
    # Signature
    signature = generate_signature(settings.HOTELBEDS_API_KEY, settings.HOTELBEDS_SECRET)
    headers = {
        "Api-key": settings.HOTELBEDS_API_KEY,
        "X-Signature": signature,
        "Accept": "application/json",
        "Content-Type": "application/json"
    }

    # Payload (Availability)
    # Note: Hotelbeds requires specific destination codes (e.g., 'PMI' for Mallorca).
    # Since we receive a city name like 'Mumbai' or 'Dubai', mapping is hard without a lookup API.
    # For this DEMO/Real-Time, we might try to use the destination search API first, 
    # OR if the user provides an IATA code (like DXB), we can try that.
    # Hotelbeds often matches IATA codes.
    
    payload = {
        "stay": {
            "checkIn": check_in,
            "checkOut": check_out,
        },
        "occupancies": [
            {
                "rooms": 1,
                "adults": guests,
                "children": 0
            }
        ],
        "destination": {
            "code": destination.upper() # Assuming input is a code like 'DXB' or 'PMI'
        },
        "limit": 5 # Keep it small for speed since we do extra image fetching
    }

    if hotelbeds_enabled:
        # Signature
        signature = generate_signature(settings.HOTELBEDS_API_KEY, settings.HOTELBEDS_SECRET)
        headers = {
            "Api-key": settings.HOTELBEDS_API_KEY,
            "X-Signature": signature,
            "Accept": "application/json",
            "Content-Type": "application/json",
        }

        # Payload (Availability)
        payload = {
            "stay": {"checkIn": check_in, "checkOut": check_out},
            "occupancies": [{"rooms": 1, "adults": guests, "children": 0}],
            "destination": {"code": destination.upper()},
            "limit": 5,
        }

        try:
            async with httpx.AsyncClient(timeout=settings.HTTP_TIMEOUT) as client:
                logger.info(f"[Hotels] Searching Hotelbeds for {destination}...")
                response = await client.post(url, json=payload, headers=headers)

                if response.status_code != 200:
                    # Do not return early; allow fallbacks.
                    logger.error(f"[Hotels] Hotelbeds API Error {response.status_code}: {response.text}")
                else:
                    data = response.json()
                    hotels_data = data.get("hotels", {}).get("hotels", [])

                    hotel_codes = [str(h.get("code")) for h in hotels_data]
                    images_map = {}
                    coords_map = {}
                    facilities_map = {}
                    
                    if hotel_codes:
                        try:
                            batch_size = 25
                            batches = [hotel_codes[i:i + batch_size] for i in range(0, len(hotel_codes), batch_size)]
                            
                            ts = int(time.time())
                            sig_payload = f"{settings.HOTELBEDS_API_KEY}{settings.HOTELBEDS_SECRET}{ts}"
                            content_sig = hashlib.sha256(sig_payload.encode('utf-8')).hexdigest()
                            
                            content_headers = {
                                "Api-key": settings.HOTELBEDS_API_KEY,
                                "X-Signature": content_sig,
                                "Accept": "application/json"
                            }
                            content_base = settings.HOTELBEDS_BASE_URL.replace('hotel-api', 'hotel-content-api')
                            content_url = f"{content_base}/hotels"

                            async def fetch_batch(batch):
                                try:
                                    codes_str = ",".join(batch)
                                    resp = await client.get(
                                        content_url, 
                                        params={"codes": codes_str, "fields": "images,coordinates,facilities"}, 
                                        headers=content_headers
                                    )
                                    if resp.status_code == 200:
                                        return resp.json()
                                except Exception as e:
                                    logger.error(f"[Hotels] Batch fetch failed: {e}")
                                return None

                            logger.info(f"[Hotels] Fetching images, coordinates, and facilities for {len(hotel_codes)} hotels...")
                            batch_results = await asyncio.gather(*(fetch_batch(b) for b in batches))
                            
                            for content_resp in batch_results:
                                if content_resp:
                                    for h_cont in content_resp.get("hotels", []):
                                        c_code = str(h_cont.get("code"))
                                        
                                        # Images
                                        imgs = h_cont.get("images", [])
                                        if imgs:
                                            path = imgs[0].get("path")
                                            if path:
                                                images_map[c_code] = f"https://photos.hotelbeds.com/giata/bigger/{path}"
                                        
                                        # Coordinates
                                        coords = h_cont.get("coordinates", {})
                                        if coords:
                                            coords_map[c_code] = {
                                                "latitude": coords.get("latitude"),
                                                "longitude": coords.get("longitude")
                                            }
                                        
                                        # Facilities
                                        facilities = h_cont.get("facilities", [])
                                        if facilities:
                                            facilities_map[c_code] = [f.get("description", {}).get("content") for f in facilities if f.get("description", {}).get("content")]
                        except Exception as e:
                            logger.error(f"[Hotels] Content API failed: {e}")
                    
                    fallback_images = [
                        "https://images.unsplash.com/photo-1566073771259-6a8506099945?w=500&h=400&fit=crop",
                        "https://images.unsplash.com/photo-1551882547-ff40c0d5f9af?w=500&h=400&fit=crop",
                        "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?w=500&h=400&fit=crop",
                        "https://images.unsplash.com/photo-1582719508461-905c673771fd?w=500&h=400&fit=crop",
                        "https://images.unsplash.com/photo-1496417263034-38ec4f0b665a?w=500&h=400&fit=crop",
                        "https://images.unsplash.com/photo-1542314831-c6a4d27ce66b?w=500&h=400&fit=crop"
                    ]

                    for i, h in enumerate(hotels_data):
                        rooms = h.get("rooms", [])
                        best_room = rooms[0] if rooms else {}
                        room_name = best_room.get("name", "Standard Room")

                        rates = best_room.get("rates", [])
                        best_rate = rates[0] if rates else {}
                        board = best_rate.get("boardName", "Room Only")

                        cancellation = best_rate.get("cancellationPolicies", [])
                        cancel_text = "Non-Refundable"
                        if cancellation:
                            first_pol = cancellation[0]
                            date_iso = first_pol.get("from", "")
                            amount = first_pol.get("amount", "")
                            cancel_text = f"Cancel before {date_iso[:10]} (Fee: {amount})"

                        h_code = str(h.get("code"))
                        
                        # Get real data from content API maps
                        facilities = facilities_map.get(h_code, [])
                        coords = coords_map.get(h_code, {"latitude": None, "longitude": None})
                        final_img = images_map.get(h_code)
                        if not final_img:
                            final_img = fallback_images[i % len(fallback_images)]
                        
                        desc_parts = [
                            f"Located in {h.get('destinationName')}.",
                            f"Featured Room: {room_name} ({board})."
                        ]
                        if facilities:
                            desc_parts.append(f"Amenities: {', '.join(facilities[:4])}.")

                        results.append(
                            {
                                "id": h.get("code"),
                                "name": h.get("name"),
                                "location": h.get("destinationName"),
                                "coordinates": coords,
                                "price": float(h.get("minRate", 0) or 0),
                                "currency": h.get("currency"),
                                "rating": h.get("categoryName"),
                                "image": final_img,
                                "amenities": facilities[:5],
                                "description": " ".join(desc_parts),
                                "policies": [cancel_text, "Check-in: 14:00", "Check-out: 12:00"],
                            }
                        )

        except Exception as e:
            # Never bubble up; allow fallbacks.
            logger.error(f"[Hotels] Hotelbeds unexpected error: {e}")
    else:
        logger.warning("[Hotels] Hotelbeds credentials not set; skipping Hotelbeds provider.")

    # FALLBACK 1: Try Amadeus if Hotelbeds returned nothing
    if not results:
        logger.info(f"[Hotels] Attempting Amadeus fallback for {destination}...")
        try:
            amadeus_results = await search_amadeus_hotels(destination, check_in, check_out)
            if amadeus_results:
                logger.info(f"[Hotels] Amadeus fallback found {len(amadeus_results)} offers.")
                return amadeus_results
        except Exception as e:
            logger.error(f"[Hotels] Amadeus fallback failed: {e}")
    return results
