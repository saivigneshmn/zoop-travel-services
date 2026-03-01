import requests
import time
import sys

URL = "https://zoop-travel-services.onrender.com/hotels/search"
PAYLOAD = {
    "destination": "DXB",
    "check_in": "2026-05-15",
    "check_out": "2026-05-20",
    "guests": 2
}

def test_endpoint():
    print(f"Polling {URL}...")
    for _ in range(30): # try for 30 times (up to 5 mins)
        try:
            res = requests.post(URL, json=PAYLOAD, timeout=60)
            if res.status_code == 200:
                print("SUCCESS! Received 200 OK")
                print(f"Data Payload length: {len(res.json().get('hotels', []))} hotels returned.")
                sys.exit(0)
            else:
                print(f"Polling... Got {res.status_code}. Waiting 10s...")
                time.sleep(10)
        except requests.exceptions.RequestException as e:
            print(f"Polling... Connection error: {e}. Waiting 10s...")
            time.sleep(10)

    print("FAILED after 5 minutes.")
    sys.exit(1)

if __name__ == "__main__":
    test_endpoint()
