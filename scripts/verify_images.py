import json
import requests
import sys

try:
    with open('hotels_data.json', 'r') as f:
        data = json.load(f)
    
    print(f"Verifying images for {len(data)} hotels...")
    for hotel in data:
        url = hotel.get('image')
        if not url:
            print(f"[MISSING] {hotel.get('name')}: No image URL")
            continue
            
        try:
            headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"}
            resp = requests.head(url, headers=headers, timeout=5)
            # Some servers block HEAD, try GET with stream if needed
            if resp.status_code == 405 or resp.status_code == 403:
                resp = requests.get(url, headers=headers, stream=True, timeout=5)
                
            status = resp.status_code
            if status == 200:
                print(f"[OK] {hotel.get('name')}")
            else:
                print(f"[FAIL] {hotel.get('name')}: HTTP {status}")
        except Exception as e:
            print(f"[ERROR] {hotel.get('name')}: {e}")

except FileNotFoundError:
    print("Error: hotels_data.json not found.")
    sys.exit(1)
except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)
