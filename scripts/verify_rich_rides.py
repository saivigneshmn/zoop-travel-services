# verify_rich_rides.py
import asyncio
import logging
import sys
import os

# Add the current directory to path
sys.path.append(os.getcwd())

from app.integrations.realtime.rides import get_ride_options

async def main():
    print("\n--- Testing Rich Data for Point-to-Point Rides ---")
    
    # Test Point to Point (Paris) to check rich attributes
    print("\n[Test] Searching for Point-to-Point (Paris)...")
    rides_p = await get_ride_options(
        "Paris Airport", 
        "Eiffel Tower",
        passengers=2
    )
    if rides_p:
         print(f"✅ SUCCESS: Received {len(rides_p)} rich options.")
         best = rides_p[0]
         print(f"Top Option: {best['type']} via {best['sub_provider']}")
         print(f"Rich Features: {', '.join(best['features'])}")
         print(f"Metrics: Performance: {best['metrics']['on_time_performance']} | Safety: {best['metrics']['safety_rating']}")
         print(f"Image: {best.get('image')}")
    else:
         print("❌ FAILED: No options found.")

if __name__ == "__main__":
    logging.getLogger("rides_module").setLevel(logging.CRITICAL)
    asyncio.run(main())
