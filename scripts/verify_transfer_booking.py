
import asyncio
import os
import sys

sys.path.append(os.getcwd())

from dotenv import load_dotenv
load_dotenv()

from app.integrations.realtime.rides import get_ride_options, book_transfer

async def verify_booking():
    print("--- Verifying Transfer Booking Logic ---")
    
    # 1. Get Options
    print("\n1. Fetching Options (Origin: BCN, Dest: Barcelona Hotel)")
    rides = await get_ride_options(
        "BCN", 
        "Barcelona Universal", 
        dest_lat=41.375, 
        dest_lon=2.169
    )
    
    if not rides:
        print("❌ No rides found.")
        return

    selected_ride = rides[0]
    rate_key = selected_ride.get("rate_key")
    print(f"   Selected Ride: {selected_ride['type']} - {selected_ride['price']} {selected_ride['currency']}")
    print(f"   RateKey: {rate_key if rate_key else 'N/A (Mock)'}")

    # 2. Attempt Booking
    print("\n2. Attempting Booking...")
    holder = {
        "name": "John",
        "surname": "Doe",
        "email": "john.doe@example.com",
        "phone": "+1234567890"
    }
    
    booking_result = await book_transfer(
        rate_key=rate_key if rate_key else "MOCK_KEY", 
        holder=holder
    )
    
    print("\n3. Booking Result:")
    print(booking_result)
    
    if booking_result.get("status") == "CONFIRMED":
        print("\n✅ Booking Verified (Confirmed)")
    else:
        print("\n⚠️ Booking Failed or Pending")

if __name__ == "__main__":
    asyncio.run(verify_booking())
