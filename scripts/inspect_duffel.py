from duffel_api import Duffel
import os

try:
    print("Attempting with headers kwarg...")
    client = Duffel(access_token="test", headers={"Duffel-Version": "v2"})
    print("Success with headers!")
except Exception as e:
    print(f"Failed with headers: {e}")

try:
    print("Attempting with api_version kwarg...")
    client = Duffel(access_token="test", api_version="v2")
    print("Success with api_version!")
except Exception as e:
    print(f"Failed with api_version: {e}")
