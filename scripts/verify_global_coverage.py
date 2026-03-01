# verify_global_coverage.py
import asyncio
import logging
import sys
import os

# Add the current directory to path
sys.path.append(os.getcwd())

from app.integrations.realtime.rides import get_ride_options

# Suppress detailed logs for cleaner output
logging.getLogger("rides_module").setLevel(logging.CRITICAL)
logging.getLogger("amadeus_module").setLevel(logging.CRITICAL)
logging.getLogger("geocoding_util").setLevel(logging.CRITICAL)
logging.getLogger("httpx").setLevel(logging.CRITICAL)

ROUTES_TO_TEST = [
    # Top Tier Hubs
    ("JFK Airport", "Times Square, NY"),
    ("Heathrow Airport", "Buckingham Palace, London"),
    ("CDG Airport", "Eiffel Tower, Paris"),
    # Secondary / Regional
    ("Madrid Airport", "Plaza Mayor, Madrid"),
    ("Dubai Airport", "Burj Khalifa, Dubai"),
    ("Mumbai Airport", "Gateway of India, Mumbai"),
    # Non-Airport (Amadeus focus)
    ("Louvre Museum", "Eiffel Tower"),
    ("Central Park, NY", "Empire State Building"),
]

async def check_route(origin, destination):
    print(f"Testing: {origin} -> {destination}")
    try:
        rides = await get_ride_options(origin, destination)
        if rides:
            provider = rides[0].get("provider", "Unknown")
            print(f"   ✅ SUCCESS ({len(rides)} options via {provider})")
            return "Working", provider, len(rides)
        else:
            print(f"   ❌ FAILED (No options found)")
            return "Failed", "N/A", 0
    except Exception as e:
        print(f"   ⚠️ ERROR: {e}")
        return "Error", "N/A", 0

async def main():
    print("\n--- Running Global Route Verification ---")
    results = []
    
    for origin, dest in ROUTES_TO_TEST:
        status, provider, count = await check_route(origin, dest)
        results.append({
            "Origin": origin,
            "Destination": dest,
            "Status": status,
            "Provider": provider,
            "Count": count
        })
        # Add slight delay to avoid rate limiting
        await asyncio.sleep(2)
        
    print("\n\n--- Final Summary Table ---")
    print(f"{'Origin':<25} | {'Destination':<25} | {'Status':<10} | {'Provider':<10} | {'Count'}")
    print("-" * 85)
    for r in results:
        print(f"{r['Origin']:<25} | {r['Destination']:<25} | {r['Status']:<10} | {r['Provider']:<10} | {r['Count']}")

if __name__ == "__main__":
    asyncio.run(main())
