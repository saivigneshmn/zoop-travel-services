import asyncio
import os
import sys

sys.path.append(os.getcwd())

from app.integrations.realtime.rides import get_ride_options
from app.integrations.ai.intent_parser import detect_intent

async def test_rides():
    print("--- Verifying Ride Integration ---")

    # 1. Test Ride Service
    print("\n[1] Testing get_ride_options...")
    rides = await get_ride_options("JFK Airport", "Times Square")
    if rides:
        print(f"✅ SUCCESS: Received {len(rides)} ride options.")
        for r in rides:
            print(f"   - {r['provider']} {r['type']}: ${r['price']} ({r['eta_mins']} mins)")
    else:
        print("❌ ERROR: No rides returned.")

    # 2. Test Intent Detection
    print("\n[2] Testing Intent Detection...")
    test_phrases = [
        ("I need a cab to the hotel", "ride"),
        ("Book an Uber", "ride"),
        ("Is there a Lyft available?", "ride"),
        ("I want to fly to Paris", "flight"),
        ("Show me hotels", "hotel")
    ]
    
    all_passed = True
    for phrase, expected in test_phrases:
        detected = detect_intent(phrase)
        if detected == expected:
            print(f"✅ '{phrase}' -> {detected}")
        else:
            print(f"❌ '{phrase}' -> {detected} (Expected: {expected})")
            all_passed = False
            
    if all_passed:
        print("\n✅ All intent tests passed.")
    else:
        print("\n❌ Some intent tests failed.")

if __name__ == "__main__":
    asyncio.run(test_rides())
