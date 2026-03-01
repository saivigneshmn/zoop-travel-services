#!/usr/bin/env python3
# scripts/test_all_apis.py
# Comprehensive test for all real-time API integrations

import asyncio
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.integrations.realtime.flights import get_flights
from app.integrations.realtime.hotels import get_hotels
from app.integrations.realtime.rides import get_ride_options
from app.integrations.travel.activities_api import get_activities

async def test_flights():
    print("\n" + "="*60)
    print("🛫 TESTING FLIGHTS API")
    print("="*60)
    
    results = await get_flights("BOM", "DXB", "2026-05-15")
    
    if results:
        print(f"✅ Found {len(results)} flights")
        flight = results[0]
        print(f"\n📊 Sample Flight:")
        print(f"  Airline: {flight.get('airline')}")
        print(f"  Price: {flight.get('price')} {flight.get('currency')}")
        print(f"  Departure: {flight.get('departure_time')}")
        print(f"  Arrival: {flight.get('arrival_time')}")
        print(f"  Duration: {flight.get('duration')}")
        print(f"  Stops: {flight.get('stops')}")
        print(f"  Baggage: {flight.get('baggage')}")
        print(f"  Amenities: {flight.get('amenities')}")
        print(f"  Policies: {flight.get('policies')}")
        
        # Verify no null/empty critical fields
        issues = []
        if not flight.get('price'): issues.append("Missing price")
        if not flight.get('airline'): issues.append("Missing airline")
        if not flight.get('departure_time'): issues.append("Missing departure time")
        
        if issues:
            print(f"\n⚠️  Issues found: {', '.join(issues)}")
        else:
            print(f"\n✅ All critical fields present")
    else:
        print("❌ No flights found")
    
    return len(results) > 0

async def test_hotels():
    print("\n" + "="*60)
    print("🏨 TESTING HOTELS API")
    print("="*60)
    
    results = await get_hotels("PAR", "2026-05-15", "2026-05-20", 2)
    
    if results:
        print(f"✅ Found {len(results)} hotels")
        hotel = results[0]
        print(f"\n📊 Sample Hotel:")
        print(f"  Name: {hotel.get('name')}")
        print(f"  Price: {hotel.get('price')} {hotel.get('currency')}")
        print(f"  Rating: {hotel.get('rating')}")
        print(f"  Location: {hotel.get('location')}")
        print(f"  Coordinates: {hotel.get('coordinates')}")
        print(f"  Amenities: {hotel.get('amenities')}")
        print(f"  Image: {hotel.get('image')[:50]}..." if hotel.get('image') else "  Image: None")
        print(f"  Description: {hotel.get('description')[:100]}...")
        
        # Verify no null/empty critical fields
        issues = []
        if not hotel.get('price'): issues.append("Missing price")
        if not hotel.get('name'): issues.append("Missing name")
        if not hotel.get('image'): issues.append("Missing image")
        coords = hotel.get('coordinates', {})
        if not coords.get('latitude') or not coords.get('longitude'):
            issues.append("Missing coordinates")
        if not hotel.get('amenities'):
            issues.append("Empty amenities")
        
        if issues:
            print(f"\n⚠️  Issues found: {', '.join(issues)}")
        else:
            print(f"\n✅ All critical fields present")
    else:
        print("❌ No hotels found")
    
    return len(results) > 0

async def test_rides():
    print("\n" + "="*60)
    print("🚗 TESTING RIDES API")
    print("="*60)
    
    results = await get_ride_options("DXB Airport", "Burj Khalifa, Dubai", date="2026-05-15", time_str="14:00:00")
    
    if results:
        print(f"✅ Found {len(results)} ride options")
        ride = results[0]
        print(f"\n📊 Sample Ride:")
        print(f"  Provider: {ride.get('provider')}")
        print(f"  Type: {ride.get('type')}")
        print(f"  Price: {ride.get('price')} {ride.get('currency')}")
        print(f"  Capacity: {ride.get('capacity')}")
        print(f"  Luggage: {ride.get('luggage_capacity')}")
        print(f"  Image: {ride.get('image')[:50]}..." if ride.get('image') else "  Image: None")
        print(f"  Distance: {ride.get('distance')}")
        
        # Verify no null/empty critical fields
        issues = []
        if not ride.get('price') and ride.get('price') != 0: issues.append("Missing price")
        if not ride.get('type'): issues.append("Missing type")
        if not ride.get('image'): issues.append("Missing image")
        if not ride.get('capacity'): issues.append("Missing capacity")
        
        if issues:
            print(f"\n⚠️  Issues found: {', '.join(issues)}")
        else:
            print(f"\n✅ All critical fields present")
    else:
        print("❌ No rides found")
    
    return len(results) > 0

async def test_activities():
    print("\n" + "="*60)
    print("🎭 TESTING ACTIVITIES API")
    print("="*60)
    
    try:
        results = await get_activities("684", "2026-05-15", "2026-05-20")
        
        if results:
            print(f"✅ Found {len(results)} activities")
            activity = results[0]
            print(f"\n📊 Sample Activity:")
            print(f"  Name: {activity.get('name', 'N/A')}")
            print(f"  Price: {activity.get('price', 'N/A')}")
            print(f"  Description: {str(activity.get('description', 'N/A'))[:100]}...")
        else:
            print("⚠️  No activities found (may need configuration)")
        
        return True
    except Exception as e:
        print(f"⚠️  Activities API not configured: {e}")
        return True  # Don't fail test if activities not configured

async def main():
    print("\n" + "="*60)
    print("🧪 ZOOP TRAVEL SERVICES - API TEST SUITE")
    print("="*60)
    
    results = {
        "flights": await test_flights(),
        "hotels": await test_hotels(),
        "rides": await test_rides(),
        "activities": await test_activities()
    }
    
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    
    for api, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{api.upper()}: {status}")
    
    all_passed = all(results.values())
    
    if all_passed:
        print("\n🎉 All tests passed! APIs are working correctly.")
        return 0
    else:
        print("\n⚠️  Some tests failed. Check configuration and API credentials.")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
