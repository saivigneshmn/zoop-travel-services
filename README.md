# Zoop Travel Services

Real-time travel booking API integrating flights, hotels, rides, and activities with live data from Duffel, Hotelbeds, and Amadeus.

## Features

- **Real-Time Flights** - Live pricing, baggage, amenities via Duffel & Amadeus
- **Real-Time Hotels** - Live availability, coordinates, images via Hotelbeds & Amadeus
- **Real-Time Rides** - Point-to-point transfers via Amadeus with GPS geocoding
- **Real-Time Activities** - Tours and experiences via Amadeus
- **Smart City Mapping** - Users enter city names, system converts to codes automatically
- **GPS Geocoding** - Automatic coordinate conversion for rides and activities
- **WebSocket Support** - Real-time streaming for conversational booking

## Quick Start

```bash
git clone https://github.com/nagasaivigneshm/zoop-travel-services.git
cd zoop-travel-services
pip install -r requirements.txt
cp .env.example .env  # Add your API keys
uvicorn app.main:app --reload
```

## API Examples

### Search Flights
```bash
POST /flights/search
{
  "origin": "Toronto",
  "destination": "Dubai",
  "date": "2026-05-15"
}
```

### Search Hotels
```bash
POST /hotels/search
{
  "destination": "Paris",
  "check_in": "2026-05-15",
  "check_out": "2026-05-20",
  "guests": 2
}
```

### Search Rides
```bash
POST /rides/search
{
  "origin": "DXB Airport",
  "destination": "Burj Khalifa",
  "date": "2026-05-15",
  "time": "14:00:00",
  "passengers": 2
}
```

### Search Activities
```bash
POST /activities/search
{
  "destination": "Riyadh",
  "start_date": "2026-05-15",
  "end_date": "2026-05-20"
}
```

## Configuration

Create `.env` file:

```env
DUFFEL_API_TOKEN=your_token
HOTELBEDS_API_KEY=your_key
HOTELBEDS_SECRET=your_secret
AMADEUS_API_KEY=your_key
AMADEUS_API_SECRET=your_secret
```

## Testing

```bash
python scripts/test_all_apis.py
```

## Documentation

- [API Documentation](PRODUCTION_READY.md) - Complete API reference
- [Additional Docs](docs/) - Detailed guides

## Tech Stack

- FastAPI
- Python 3.11+
- Duffel, Hotelbeds, Amadeus APIs
- OpenStreetMap Nominatim (Geocoding)
- WebSocket support

## Saudi Arabia Ready

Fully optimized for Saudi Arabian markets:
- ✅ Flights: RUH, JED, MED, DMM, AHB airports mapped
- ✅ Hotels: All major Saudi cities supported
- ✅ Rides: GPS geocoding works nationwide
- ✅ Activities: Amadeus integration for all regions

## License

MIT