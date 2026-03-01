import asyncio
import logging
import sys
import os

# Add the project root to sys.path
sys.path.append(os.getcwd())

from app.integrations.realtime.uber_client import get_uber_estimates
from app.integrations.realtime.rides import get_ride_options

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("verify_uber")

async def test_uber_direct():
    print("\n--- [1] Testing uber_client.get_uber_estimates directly ---")
    # Coordinates for Times Square to JFK
    start_lat, start_lng = 40.7580, -73.9855
    end_lat, end_lng = 40.6413, -73.7781
    
    rides = await get_uber_estimates(start_lat, start_lng, end_lat, end_lng)
    
    if rides:
        print(f"✅ SUCCESS: Received {len(rides)} Uber ride options.")
        for r in rides:
            print(f"   - {r['provider']} {r['type']}: ${r['price']} ({r['eta_mins']} mins) - {r['description']}")
    else:
        print("❌ FAILED: No Uber rides returned. Check logs for Auth errors.")

async def test_ride_integration():
    print("\n--- [2] Testing app.integrations.realtime.rides.get_ride_options ---")
    origin = "JFK" # Mock route
    destination = "Times Square"
    
    rides = await get_ride_options(origin, destination)
    
    if rides:
        print(f"✅ SUCCESS: Total {len(rides)} options returned.")
        for r in rides[:5]:
            print(f"   - [{r['provider']}] {r['type']}: ${r['price']} ({r.get('eta_mins', '?')} mins)")
    else:
        print("❌ FAILED: No options returned from integrated function.")

if __name__ == "__main__":
    asyncio.run(test_uber_direct())
    asyncio.run(test_ride_integration())
