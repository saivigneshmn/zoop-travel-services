import asyncio
import logging
from app.integrations.realtime.amadeus_client import get_amadeus_transfers
from app.utils.geocoding import get_coordinates

logging.basicConfig(level=logging.INFO)

async def test_transfers():
    origin = "DXB Airport"
    destination = "Burj Khalifa, Dubai"
    
    origin_coords = get_coordinates(origin)
    dest_coords = get_coordinates(destination)
    
    if origin_coords and dest_coords:
        start_lat, start_lng = origin_coords
        end_lat, end_lng = dest_coords
        print(f"Origin: {start_lat}, {start_lng}")
        print(f"Destination: {end_lat}, {end_lng}")
        
        rides = await get_amadeus_transfers(start_lat, start_lng, end_lat, end_lng, "2026-05-15", "14:00:00")
        print(f"Found {len(rides)} rides via Amadeus.")
    else:
        print("Geocoding failed.")

if __name__ == "__main__":
    asyncio.run(test_transfers())
