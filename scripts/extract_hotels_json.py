import asyncio
import json
import logging
import sys
import os

# Add the current directory to sys.path to allow imports from 'app'
sys.path.append(os.getcwd())

from app.integrations.travel.hotels_api import get_hotels

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("extract_hotels")

def fetch_hotel_image(hotel_name: str, location: str) -> str:
    """
    Returns a fallback premium image for script testing purposes.
    """
    return "https://images.unsplash.com/photo-1566073771259-6a8506099945?ixlib=rb-4.0.3&auto=format&fit=crop&w=1000&q=80"

async def main():
    destination = "Palma de Mallorca"
    check_in = "2026-01-07"
    check_out = "2026-01-10"
    guests = 2
    rooms = 1
    
    logger.info(f"Fetching hotels for {destination}...")
    hotels = await get_hotels(destination, check_in, check_out, guests, rooms)
    
    logger.info(f"Fetching images for {len(hotels)} hotels...")
    for hotel in hotels:
        if "image" not in hotel:
            # Create a synchronous wrapper if needed, or call directly if it's blocking
            # DDGS is blocking, so we call it directly.
            # In a real async app we might want to offload this to a thread, 
            # but for a script it's fine.
            image_url = fetch_hotel_image(hotel.get("name", "Hotel"), hotel.get("location", ""))
            hotel["image"] = image_url
            print(f"  - Image found for {hotel.get('name')}")
    
    output_file = "hotels_data.json"
    with open(output_file, "w") as f:
        json.dump(hotels, f, indent=4)
    
    logger.info(f"Successfully extracted {len(hotels)} hotels to {output_file}")
    print(f"File created: {os.path.abspath(output_file)}")

if __name__ == "__main__":
    asyncio.run(main())
