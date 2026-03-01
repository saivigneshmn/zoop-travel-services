# verify_smart_prioritization.py
import asyncio
import logging
import sys
import os

# Add the current directory to path
sys.path.append(os.getcwd())

from app.integrations.realtime.rides import get_ride_options

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("verify_priority")

async def test_airport_priority():
    print("\n--- [1] Testing Airport -> Hotel Route ---")
    origin = "JFK Airport"
    destination = "Times Square Hotel"
    
    # This should trigger the 'is_airport_route' logic
    rides = await get_ride_options(origin, destination)
    
    if rides:
        print(f"✅ SUCCESS: Received {len(rides)} options.")
        for r in rides[:3]:
            print(f"   - [{r['provider']}] {r['type']} | Label: {r.get('service_level')} | Desc: {r.get('description')}")
    else:
        print("❌ FAILED: No rides returned.")

async def test_activity_priority():
    print("\n--- [2] Testing Hotel -> Activity Route ---")
    origin = "Standard Hotel"
    destination = "Museum of Art"
    
    # This should be treated as a standard activity route
    rides = await get_ride_options(origin, destination)
    
    if rides:
        print(f"✅ SUCCESS: Received {len(rides)} options.")
        for r in rides[:3]:
            print(f"   - [{r['provider']}] {r['type']} | Label: {r.get('service_level')} | Desc: {r.get('description')}")
    else:
        print("❌ FAILED: No rides returned.")

if __name__ == "__main__":
    asyncio.run(test_airport_priority())
    asyncio.run(test_activity_priority())
