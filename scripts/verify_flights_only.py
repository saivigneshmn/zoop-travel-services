import asyncio
import os
import sys

# Ensure we can import from app
sys.path.append(os.getcwd())

from dotenv import load_dotenv
load_dotenv()

from app.integrations.realtime.flights import get_flights

async def main():
    print("--- Verifying Duffel Flights Only ---")
    try:
        flights = await get_flights("BOM", "DXB", "2026-03-15") # Future date
        if flights:
            print(f"✅ SUCCESS: Found {len(flights)} flights.")
            print(f"Example: {flights[0]['airline']} - {flights[0]['price']} {flights[0]['currency']}")
        else:
            print("⚠️ WARNING: No flights found. Check API Token or Route.")
    except Exception as e:
        print(f"❌ ERROR: Duffel failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())
