import asyncio
import sys
import logging

logging.basicConfig(level=logging.INFO)

from app.utils.images import get_vehicle_image
from app.integrations.realtime.hotels import fetch_hotel_image

async def run_test():
    print("Testing vehicle image (Toyota Prius)...")
    v_url = await get_vehicle_image("Toyota Prius")
    print(f"Vehicle URL: {v_url}")

    print("\nTesting hotel image (Burj Al Arab, Dubai)...")
    h_url = await fetch_hotel_image("Burj Al Arab", "Dubai")
    print(f"Hotel URL: {h_url}")

if __name__ == "__main__":
    asyncio.run(run_test())
