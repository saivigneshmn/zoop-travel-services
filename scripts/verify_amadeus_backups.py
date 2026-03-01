# verify_amadeus_backups.py
import asyncio
import logging
import sys
import os

# Add the current directory to path
sys.path.append(os.getcwd())

from app.integrations.realtime.amadeus_client import search_amadeus_flights, search_amadeus_hotels
from app.integrations.realtime.flights import get_flights
from app.integrations.realtime.hotels import get_hotels

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("verify_backups")

async def test_flight_backup():
    print("\n--- [1] Testing Amadeus Flight Search ---")
    # Coordinates for Madrid (MAD) to Paris (CDG)
    origin = "MAD"
    destination = "CDG"
    date = "2026-05-15"
    
    flights = await search_amadeus_flights(origin, destination, date)
    if flights:
        print(f"✅ SUCCESS: Received {len(flights)} flight options from Amadeus.")
        for f in flights[:3]:
            print(f"   - {f['airline']} - {f['currency']} {f['price']} ({f['departure_time']})")
    else:
        print("❌ FAILED: No flights returned from Amadeus.")

async def test_hotel_backup():
    print("\n--- [2] Testing Amadeus Hotel Search ---")
    # City code for London
    city = "LON"
    check_in = "2026-06-01"
    check_out = "2026-06-05"
    
    hotels = await search_amadeus_hotels(city, check_in, check_out)
    if hotels:
        print(f"✅ SUCCESS: Received {len(hotels)} hotel options from Amadeus.")
        for h in hotels[:3]:
            print(f"   - {h['name']} - {h['currency']} {h['price']}")
    else:
        print("❌ FAILED: No hotels returned from Amadeus.")

if __name__ == "__main__":
    asyncio.run(test_flight_backup())
    asyncio.run(test_hotel_backup())
