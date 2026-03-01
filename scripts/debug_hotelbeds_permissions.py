
import asyncio
import time
import hashlib
import httpx
import os
import sys
from dotenv import load_dotenv

# Load env vars
load_dotenv()
sys.path.append(os.getcwd())

API_KEY = os.getenv("HOTELBEDS_API_KEY")
SECRET = os.getenv("HOTELBEDS_SECRET")

def get_signature():
    timestamp = str(int(time.time()))
    payload = f"{API_KEY}{SECRET}{timestamp}"
    return hashlib.sha256(payload.encode('utf-8')).hexdigest()

async def check_permissions():
    print(f"--- Hotelbeds Permission Check ---")
    print(f"API Key: {API_KEY[:4]}****" if API_KEY else "MISSING")
    
    if not API_KEY or not SECRET:
        print("❌ Credentials missing in .env")
        return

    headers = {
        "Api-key": API_KEY,
        "X-Signature": get_signature(),
        "Accept": "application/json"
    }

    async with httpx.AsyncClient() as client:
        # 1. Test HOTELS API (Known to work)
        print("\n1. Testing HOTELS API (Status Endpoint)...")
        try:
            # Simple status check for Hotels
            url_hotels = "https://api.test.hotelbeds.com/hotel-api/1.0/status"
            resp_hotels = await client.get(url_hotels, headers=headers)
            if resp_hotels.status_code == 200:
                print("✅ HOTELS API is ACTIVE (200 OK)")
            else:
                print(f"⚠️ HOTELS API Error: {resp_hotels.status_code}")
        except Exception as e:
            print(f"❌ Connection Error (Hotels): {e}")

        # 2. Test TRANSFERS API (Suspected 403)
        print("\n2. Testing TRANSFERS API (Availability/Status)...")
        
        # Transfers often uses a different base structure, but let's try a simple Availability call
        # Since there is no simple 'status' endpoint documented publicly for Transfers 1.0 commonly,
        # we will try the exact call we used in the app but with hardcoded valid data.
        
        # Example: BCN Airport to a known Hotel or Location
        # From: IATA 'BCN'
        # To: ATLAS '57' (Hotel code from docs example) or just GPS
        # We'll use the doc example exactly to rule out data errors.
        
        date_str = "2026-05-20T12:00:00" # Future date
        url_transfers = (
            "https://api.test.hotelbeds.com/transfer-api/1.0/availability/"
            "en/from/IATA/BCN/to/IATA/PMI/2026-05-20T12:00:00/1/0/0"
        )
        # Note: BCN to PMI is a flight? standard example usually uses simple points.
        # Let's use the code logic: From IATA BCN to IATA BCN (just to check auth) or similar.
        # Better: From IATA 'BCN' to ATLAS '57' (Hotel)
        
        url_transfers = (
            "https://api.test.hotelbeds.com/transfer-api/1.0/availability/"
            "en/from/IATA/BCN/to/ATLAS/57/2026-05-20T12:00:00/2/0/0"
        )

        print(f"   Requesting: {url_transfers}")
        try:
            resp_transfers = await client.get(url_transfers, headers=headers)
            
            print(f"   Status Code: {resp_transfers.status_code}")
            print(f"   Response: {resp_transfers.text[:300]}...")
            
            if resp_transfers.status_code == 200:
                print("✅ TRANSFERS API is ACTIVE")
            elif resp_transfers.status_code == 403:
                print("❌ TRANSFERS API is FORBIDDEN (403)")
                print("   👉 This confirms the API Key does NOT have 'Transfers' product enabled.")
                print("   👉 Solution: Ask the account holder to enable 'Transfers' in the Hotelbeds Application settings.")
            else:
                print(f"⚠️ Unexpected Error: {resp_transfers.status_code}")
                
        except Exception as e:
            print(f"❌ Connection Error (Transfers): {e}")

if __name__ == "__main__":
    asyncio.run(check_permissions())
