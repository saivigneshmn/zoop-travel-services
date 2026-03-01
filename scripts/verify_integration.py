import asyncio
import os
import sys

# Ensure we can import from app
sys.path.append(os.getcwd())

from dotenv import load_dotenv
load_dotenv()

from app.integrations.realtime.flights import get_flights
from app.integrations.realtime.hotels import get_hotels

async def main():
    print("--- Verifying Real-Time Integrations ---")
    
    # 1. Test Duffel Flights
    print("\n[1] Testing Duffel Flights (BOM -> DXB)...")
    try:
        flights = await get_flights("BOM", "DXB", "2026-03-15") # Future date
        if flights:
            print(f"✅ SUCCESS: Found {len(flights)} flights.")
            f = flights[0]
            print(f"   Airline: {f['airline']} | Rating: {f.get('rating')} | OnTime: {f.get('on_time_perf')}")
            print(f"   Price: {f['price']} {f['currency']} | Baggage: {f.get('baggage')}")
            print(f"   Amenities: {f.get('amenities')}")
            print(f"   Policies: {f.get('policies')}")
            print(f"   Seat: {f.get('seat_pitch')}")
            print(f"   Layovers: {f.get('layovers')}")
        else:
            print("⚠️ WARNING: No flights found. Check API Token or Route.")
    except Exception as e:
        print(f"❌ ERROR: Duffel failed: {e}")

    # 2. Test Hotelbeds Hotels
    print("\n[2] Testing Hotelbeds (Dubai / DXB)...")
    try:
        # Note: Hotelbeds often needs specific codes. We'll try DXB or typical Dubai code if known.
        # Hotelbeds destination parsing is tricky without a lookup.
        # Let's try 'DXB' as destination (Airport code often works) or 'PMI' (Mallorca - test destination)
        
        # Test 1: DXB
        print("   Searching for DXB...")
        hotels = await get_hotels("DXB", "2026-03-15", "2026-03-18", 2)
        if hotels:
             print(f"✅ SUCCESS: Found {len(hotels)} hotels in DXB.")
             if hotels[0].get('image'):
                 print(f"   Image found: {hotels[0]['image']}")
             else:
                 print("   ⚠️ No image found for first hotel.")
             
             print(f"   Desc: {hotels[0].get('description')}")
             print(f"   Amenities: {hotels[0].get('amenities')}")
             print(f"   Policies: {hotels[0].get('policies')}")
        else:
            print("   ⚠️ No hotels found for DXB. Trying PMI (Test Destination)...")
            
            # Test 2: PMI (Mallorca) - Standard Hotelbeds Test
            hotels_pmi = await get_hotels("PMI", "2026-03-15", "2026-03-18", 2)
            if hotels_pmi:
                print(f"✅ SUCCESS: Found {len(hotels_pmi)} hotels in PMI.")
            else:
                print("❌ ERROR: No hotels found even in PMI.")

    except Exception as e:
        print(f"❌ ERROR: Hotelbeds failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())
