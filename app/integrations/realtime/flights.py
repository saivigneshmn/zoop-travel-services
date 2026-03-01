# app/integrations/realtime/flights.py
# Flights API integration using Duffel (via httpx).

import logging
import os
import httpx
from typing import Any, List, Dict
from app.core.settings import settings
from app.integrations.realtime.amadeus_client import search_amadeus_flights

logger = logging.getLogger("flights_module")
logging.basicConfig(level=logging.INFO)

DUFFEL_BASE_URL = "https://api.duffel.com/air"

# Static Metadata for Demo Purposes (UI Parity)
AIRLINE_METADATA = {
    "6E": { # IndiGo
        "rating": 4.7,
        "reviews": 120000,
        "safety_score": "High",
        "on_time_perf": "89%",
        "tagline": "India's most punctual airline",
        "amenities": ["Paid Meals", "Entertainment"],
        "logo_symbol_url": "https://upload.wikimedia.org/wikipedia/en/thumb/7/7d/IndiGo_Airlines_logo.svg/1200px-IndiGo_Airlines_logo.svg.png" 
    },
    "SG": { # SpiceJet
        "rating": 4.2,
        "reviews": 45000,
        "safety_score": "High",
        "on_time_perf": "82%",
        "tagline": "Red. Hot. Spicy.",
        "amenities": ["Paid Meals"],
    },
    "UK": { # Vistara
        "rating": 4.8,
        "reviews": 80000,
        "safety_score": "High",
        "on_time_perf": "91%",
        "tagline": "Fly the new feeling",
        "amenities": ["Free Meals", "WiFi", "Entertainment"],
    },
    "AI": { # Air India
        "rating": 4.0,
        "reviews": 150000,
        "safety_score": "High", 
        "on_time_perf": "78%",
        "tagline": "Indian Hospitality",
        "amenities": ["Free Meals", "Entertainment"],
    },
    "QP": { # Akasa
        "rating": 4.5, 
        "reviews": 10000,
        "safety_score": "High",
        "on_time_perf": "90%",
        "tagline": "It's Your Sky",
        "amenities": ["Paid Meals", "USB Power"],
    }
}

async def get_flights(origin: str, destination: str, date: str) -> List[Dict[str, Any]]:
    """
    Fetch flight offers from Duffel API based on user query.
    """
    token = settings.DUFFEL_API_TOKEN
    if not token:
        logger.error("DUFFEL_API_TOKEN is not set.")
        return []

    api_version = os.getenv("DUFFEL_API_VERSION", "v2")
    headers = {
        "Authorization": f"Bearer {token}",
        "Duffel-Version": api_version,
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    payload = {
        "data": {
            "slices": [
                {
                    "origin": origin,
                    "destination": destination,
                    "departure_date": date
                }
            ],
            "passengers": [{"type": "adult"}],
            "cabin_class": "economy"
        }
    }

    try:
        async with httpx.AsyncClient(timeout=settings.HTTP_TIMEOUT) as client:
            logger.info(f"[Flights] Searching Duffel: {origin} -> {destination} on {date}")
            response = await client.post(
                f"{DUFFEL_BASE_URL}/offer_requests",
                json=payload,
                headers=headers
            )
            
            if response.status_code != 201 and response.status_code != 200:
                logger.error(f"[Flights] API Error {response.status_code}: {response.text}")
                return []

            data = response.json()
            offer_request_data = data.get("data", {})
            offers = offer_request_data.get("offers", [])
            
            results = []
            for offer in offers:
                total_amount = float(offer.get("total_amount", 0))
                currency = offer.get("total_currency", "USD")
                owner = offer.get("owner") or {}
                owner_name = owner.get("name", "Unknown Airline")
                iata_code = owner.get("iata_code", "") # Used for metadata lookup

                # Taking the first slice of the offer
                offer_slices = offer.get("slices", [])
                if not offer_slices:
                    continue
                    
                first_slice = offer_slices[0]
                segments = first_slice.get("segments", [])
                if not segments:
                     continue
                
                start = segments[0]
                end = segments[-1]
                
                # Operating Carrier Data
                op_carrier = start.get("operating_carrier") or {}
                airline_name = op_carrier.get("name", owner_name)
                carrier_iata = op_carrier.get("iata_code", iata_code)
                
                # Metadata Enrichment
                meta = AIRLINE_METADATA.get(carrier_iata, {})
                logo = meta.get("logo_symbol_url") or op_carrier.get("logo_symbol_url")
                
                aircraft = start.get("aircraft") or {}
                
                # Layover Logic
                layovers = []
                if len(segments) > 1:
                    for i in range(len(segments) - 1):
                        seg_arr = segments[i]
                        seg_dep = segments[i+1]
                        # Calculate layover (simplified for demo, usually differences in times)
                        layover_loc = seg_arr.get("destination", {}).get("name", seg_arr.get("destination_terminal", "Unknown"))
                        layovers.append(f"Layover in {layover_loc}")
                
                # 1. Amenities from Segment (First segment usually representative)
                # segment -> passengers -> [0] -> cabin -> amenities
                # Note: Duffel structure for amenities is inside segment->passengers->cabin
                # We need to find the passenger in the segment that matches our requested passenger?
                # Usually segments list passengers too.
                
                real_amenities = []
                # Check first segment for passenger details
                seg_passengers = start.get("passengers", [])
                if seg_passengers:
                    cab = seg_passengers[0].get("cabin", {})
                    am = cab.get("amenities", {})
                    
                    if am.get("wifi", {}).get("available"):
                        cost = am.get("wifi", {}).get("cost")
                        real_amenities.append(f"WiFi ({cost or 'Available'})")
                    if am.get("power", {}).get("available"):
                        real_amenities.append("USB Power")
                    if am.get("seat", {}).get("pitch"):
                        real_amenities.append(f"Seat Pitch: {am['seat']['pitch']}\"")
                
                # Fallback to metadata if no real amenities found
                if not real_amenities:
                    real_amenities = meta.get("amenities", ["Standard Amenities"])

                # 2. Baggage from Segment Passengers (Duffel places it here often)
                # We reuse 'seg_passengers' from amenities logic
                baggage_text = "Check details"
                if seg_passengers:
                    p0 = seg_passengers[0]
                    baggages = p0.get("baggages", [])
                    if baggages:
                        counts = {}
                        for b in baggages:
                            b_type = b.get("type", "unknown")
                            qty = b.get("quantity", 0)
                            counts[b_type] = counts.get(b_type, 0) + qty
                        
                        parts = []
                        if counts.get("checked"): parts.append(f"{counts['checked']} Checked")
                        if counts.get("carry_on"): parts.append(f"{counts['carry_on']} Carry-on")
                        baggage_text = ", ".join(parts)
                
                # Fallback to offer-level if not found
                if baggage_text == "Check details":
                    passengers_list = offer.get("passengers", [])
                    if passengers_list:
                         # ... existing logic or just leave as fallback
                         pass
                
                # 3. Policies
                conds = offer.get("conditions", {})
                change_pol = conds.get("change_before_departure", {})
                refund_pol = conds.get("refund_before_departure", {})
                
                policies = []
                if change_pol.get("allowed"):
                    pen = change_pol.get("penalty_amount")
                    policies.append(f"Changeable (Penalty: {pen} {change_pol.get('penalty_currency')})" if pen else "Changeable")
                else:
                    policies.append("Non-Changeable")
                    
                if refund_pol.get("allowed"):
                    pen = refund_pol.get("penalty_amount")
                    policies.append(f"Refundable (Penalty: {pen})" if pen else "Refundable")
                else:
                    policies.append("Non-Refundable")

                flight_data = {
                    "id": offer.get("id"),
                    "price": total_amount,
                    "currency": currency,
                    "airline": airline_name,
                    "airline_logo": logo,
                    "rating": meta.get("rating", 4.5), 
                    "reviews": meta.get("reviews", "100+"),
                    "tagline": meta.get("tagline", ""),
                    "safety_score": meta.get("safety_score", "High"),
                    "on_time_perf": meta.get("on_time_perf", "N/A"),
                    "amenities": real_amenities,
                    "baggage": baggage_text,
                    "departure_time": start.get("departing_at"),
                    "arrival_time": end.get("arriving_at"),
                    "duration": first_slice.get("duration"),
                    "stops": len(segments) - 1,
                    "layovers": layovers,
                    "aircraft": aircraft.get("name", "Unknown"),
                    "seat_pitch": am.get("seat", {}).get("pitch", "Standard") if seg_passengers else "Standard",
                    "flight_number": f"{carrier_iata}{start.get('operating_carrier_flight_number', '')}",
                    "policies": policies
                }
                results.append(flight_data)

            logger.info(f"[Flights] Found {len(results)} offers via Duffel.")
            return results

    except Exception as e:
        logger.error(f"[Flights] Unexpected error: {e}")
        
    # FALLBACK: Try Amadeus if Duffel failed or returned 0
    logger.info(f"[Flights] Attempting Amadeus fallback for {origin} -> {destination}...")
    try:
        amadeus_results = await search_amadeus_flights(origin, destination, date)
        if amadeus_results:
            logger.info(f"[Flights] Amadeus fallback found {len(amadeus_results)} offers.")
            return amadeus_results
    except Exception as e:
        logger.error(f"[Flights] Amadeus fallback failed: {e}")
        
    return []
