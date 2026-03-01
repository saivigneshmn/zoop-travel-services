import asyncio
import logging
import sys
import os

# Add the project root to sys.path
sys.path.append(os.getcwd())

from app.integrations.realtime.amadeus_client import get_amadeus_transfers
from app.integrations.realtime.rides import get_ride_options

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("verify_amadeus")

async def test_amadeus_multi_routes():
    print("\n--- [1] Testing multiple routes in Amadeus Sandbox ---")
    routes = [
        ("Madrid Airport", "Madrid Center", 40.4722, -3.5609, 40.4168, -3.7038),
        ("Barcelona Airport", "Barcelona Center", 41.2974, 2.0833, 41.3851, 2.1734),
        ("London Heathrow", "London Center", 51.4700, -0.4543, 51.5074, -0.1278),
        ("Paris CDG", "Paris Center", 49.0097, 2.5479, 48.8566, 2.3522),
        ("NYC JFK", "Times Square", 40.6413, -73.7781, 40.7580, -73.9855),
    ]
    
    for start_name, end_name, slat, slng, elat, elng in routes:
        print(f"\nTesting: {start_name} -> {end_name}...")
        transfers = await get_amadeus_transfers(slat, slng, elat, elng)
        if transfers:
            print(f"✅ SUCCESS: Received {len(transfers)} options for {start_name}.")
        else:
            print(f"ℹ️ No offers for {start_name} in Sandbox.")

if __name__ == "__main__":
    asyncio.run(test_amadeus_multi_routes())
