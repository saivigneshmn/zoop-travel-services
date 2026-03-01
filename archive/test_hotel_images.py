import asyncio
from app.integrations.realtime.hotels import get_hotels
from dotenv import load_dotenv
import json
import logging

load_dotenv()
logging.basicConfig(level=logging.ERROR)

async def main():
    print("Fetching DXB hotels...")
    results = await get_hotels('DXB', '2026-05-15', '2026-05-20', 2)
    print(f"Found {len(results)} hotels.")
    
    images_found = sum(1 for h in results if h.get("image") and "hotelbeds.com" in h.get("image"))
    unsplash = sum(1 for h in results if h.get("image") and "unsplash.com" in h.get("image"))
    
    print(f"Native Hotelbeds images: {images_found}")
    print(f"Unsplash backups: {unsplash}")
    
    if len(results) > 0:
        print("\nFirst hotel:")
        print(json.dumps(results[0], indent=2))

if __name__ == "__main__":
    asyncio.run(main())
