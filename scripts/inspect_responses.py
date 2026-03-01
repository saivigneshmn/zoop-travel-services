import asyncio
import os
import sys
import json
import httpx
from dotenv import load_dotenv

# Ensure we can import from app
sys.path.append(os.getcwd())
load_dotenv()

from app.core.settings import settings

async def inspect():
    print("--- Inspecting Raw API Responses ---")
    
    # 1. Duffel (Flights)
    duffel_token = settings.DUFFEL_API_TOKEN
    headers = {
        "Authorization": f"Bearer {duffel_token}",
        "Duffel-Version": "v2",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
    payload = {
        "data": {
            "slices": [
                {"origin": "BOM", "destination": "DXB", "departure_date": "2026-03-15"}
            ],
            "passengers": [{"type": "adult"}],
            "cabin_class": "economy"
        }
    }
    
    async with httpx.AsyncClient() as client:
        print("Fetching Duffel Flights...")
        resp = await client.post("https://api.duffel.com/air/offer_requests", json=payload, headers=headers)
        if resp.status_code == 201:
            data = resp.json()
            offers = data.get("data", {}).get("offers", [])
            if offers:
                with open("duffel_debug.json", "w") as f:
                    json.dump(offers[0], f, indent=2)
                print("✅ Saved duffel_debug.json")
        else:
            print(f"❌ Duffel Failed: {resp.text}")

    # 2. Hotelbeds (Hotels) - using the existing function logic but dumping raw
    if settings.HOTELBEDS_API_KEY and settings.HOTELBEDS_SECRET:
         # We need to compute signature manually or import (ignoring import issues, re-implementing briefly for standalone)
        import time
        import hashlib
        timestamp = str(int(time.time()))
        sig_payload = f"{settings.HOTELBEDS_API_KEY}{settings.HOTELBEDS_SECRET}{timestamp}"
        signature = hashlib.sha256(sig_payload.encode('utf-8')).hexdigest()
        
        headers = {
            "Api-key": settings.HOTELBEDS_API_KEY,
            "X-Signature": signature,
            "Accept": "application/json",
            "Content-Type": "application/json"
        }
        hb_payload = {
            "stay": {"checkIn": "2026-03-15", "checkOut": "2026-03-16"},
            "occupancies": [{"rooms": 1, "adults": 2, "children": 0}],
            "destination": {"code": "DXB"},
            "limit": 1
        }
        
        async with httpx.AsyncClient() as client:
            print("Fetching Hotelbeds Hotels...")
            resp = await client.post(f"{settings.HOTELBEDS_BASE_URL}/hotels", json=hb_payload, headers=headers)
            if resp.status_code == 200:
                data = resp.json()
                hotels = data.get("hotels", {}).get("hotels", [])
                if hotels:
                    with open("hotelbeds_debug.json", "w") as f:
                        json.dump(hotels[0], f, indent=2)
                    print("✅ Saved hotelbeds_debug.json")
            else:
                print(f"❌ Hotelbeds Failed: {resp.text}")

if __name__ == "__main__":
    asyncio.run(inspect())
