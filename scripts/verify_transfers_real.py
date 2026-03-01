
import asyncio
import os
import sys

sys.path.append(os.getcwd())

from dotenv import load_dotenv
load_dotenv()

from app.integrations.realtime.rides import get_ride_options

async def test_transfers():
    print("--- Verifying Hotelbeds Transfers Integration ---")

    # Case 1: Without Coordinates (Should trigger fallback immediately)
    print("\n[Case 1] Origin: JFK (IATA), Dest: Times Square (No GPS)")
    rides_no_gps = await get_ride_options("JFK", "Times Square")
    print(f"   Received {len(rides_no_gps)} rides.")
    print(f"   First Provider: {rides_no_gps[0]['provider']}")
    
    # Case 2: With Coordinates (Should try API, then fallback if 403)
    # Using Barcelona coordinates from the user's example
    print("\n[Case 2] Origin: BCN (IATA), Dest: Barcelona Universal (GPS: 41.375, 2.169)")
    
    # Note: get_ride_options expects origin string. 
    # Logic inside tries to use 3-letter code as IATA.
    rides_gps = await get_ride_options(
        origin="BCN", 
        destination="Barcelona Universal",
        dest_lat=41.375, 
        dest_lon=2.169
    )
    
    print(f"   Received {len(rides_gps)} rides.")
    if rides_gps:
        first = rides_gps[0]
        print(f"   Provider: {first['provider']}")
        print(f"   Type: {first['type']}")
        print(f"   Price: {first['price']} {first['currency']}")
        
    print("\n--- End Verification ---")

if __name__ == "__main__":
    asyncio.run(test_transfers())
