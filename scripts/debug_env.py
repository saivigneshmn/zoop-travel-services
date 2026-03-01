import os
from dotenv import load_dotenv

print("1. Loading dotenv...")
load_dotenv()
print(f"DUFFEL_API_TOKEN in os.environ: {os.environ.get('DUFFEL_API_TOKEN')}")

print("2. Importing settings...")
import sys
sys.path.append(os.getcwd())
from app.core.settings import settings

print(f"DUFFEL_API_TOKEN in settings: {settings.DUFFEL_API_TOKEN}")
print(f"Base URL for Hotels (Checking generic): {settings.HOTELBEDS_BASE_URL}")
