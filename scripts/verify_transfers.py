import asyncio
import time
import hashlib
import httpx
import os
import sys

# Add project root to path
sys.path.append(os.getcwd())

from dotenv import load_dotenv
load_dotenv()

API_KEY = os.getenv("HOTELBEDS_API_KEY")
SECRET = os.getenv("HOTELBEDS_SECRET")
BASE_URL = "https://api.test.hotelbeds.com/transfer-api/1.0"

def generate_signature(api_key: str, secret: str) -> str:
    timestamp = str(int(time.time()))
    payload = f"{api_key}{secret}{timestamp}"
    return hashlib.sha256(payload.encode('utf-8')).hexdigest()

async def check_transfer_status():
    if not API_KEY or not SECRET:
        print("❌ ERROR: HOTELBEDS_API_KEY or HOTELBEDS_SECRET not set.")
        return

    print(f"Testing Hotelbeds Transfers API at {BASE_URL}...")
    headers = {
        "Api-key": API_KEY,
        "X-Signature": generate_signature(API_KEY, SECRET),
        "Accept": "application/json",
        "Content-Type": "application/json"
    }

    async with httpx.AsyncClient() as client:
        try:
            # 1. Check Status
            resp = await client.get(f"{BASE_URL}/status", headers=headers)
            print(f"Status Endpoint: {resp.status_code}")
            print(resp.text)
            
            if resp.status_code == 200:
                print("✅ Transfer API is accessible!")
            else:
                print("⚠️ Transfer API might be disabled or incorrect URL.")

        except Exception as e:
            print(f"❌ Connection Failed: {e}")

if __name__ == "__main__":
    asyncio.run(check_transfer_status())
