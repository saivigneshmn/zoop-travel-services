# City Name Mapping - User Input Handling

## Problem Solved

Users enter **city names** like:
- "Toronto"
- "Paris"  
- "Dubai"
- "New York"

But APIs require **IATA codes**:
- Flights API: `YYZ`, `PAR`, `DXB`, `NYC`
- Hotels API: `YTO`, `PAR`, `DXB`, `NYC`

## Solution

Automatic city name → code conversion in all API routes.

---

## Supported Cities (80+ Major Cities)

### North America
Toronto, New York, Los Angeles, Chicago, Miami, San Francisco, Boston, Washington, Seattle, Las Vegas, Vancouver, Montreal

### Europe
London, Paris, Madrid, Barcelona, Rome, Milan, Amsterdam, Berlin, Munich, Vienna, Zurich, Geneva, Brussels, Lisbon, Dublin, Athens, Istanbul, Moscow

### Middle East
Dubai, Abu Dhabi, Doha, Riyadh, Jeddah, Kuwait, Muscat, Beirut, Amman, Tel Aviv, Cairo

### Asia
Tokyo, Osaka, Seoul, Beijing, Shanghai, Hong Kong, Singapore, Bangkok, Kuala Lumpur, Jakarta, Manila, Delhi, Mumbai, Bangalore, Chennai, Hyderabad, Kolkata

### Australia & Oceania
Sydney, Melbourne, Brisbane, Perth, Auckland

### South America
São Paulo, Rio de Janeiro, Buenos Aires, Santiago, Lima, Bogotá

### Africa
Johannesburg, Cape Town, Nairobi, Lagos, Casablanca

---

## How It Works

### Flights API
```bash
# User sends city name
POST /flights/search
{
  "origin": "Toronto",        # User enters city name
  "destination": "Dubai",     # User enters city name
  "date": "2026-05-15"
}

# System converts automatically
origin: "Toronto" → "YYZ"
destination: "Dubai" → "DXB"

# Calls Duffel/Amadeus with codes
get_flights("YYZ", "DXB", "2026-05-15")
```

### Hotels API
```bash
# User sends city name
POST /hotels/search
{
  "destination": "Paris",     # User enters city name
  "check_in": "2026-05-15",
  "check_out": "2026-05-20",
  "guests": 2
}

# System converts automatically
destination: "Paris" → "PAR"

# Calls Hotelbeds with code
get_hotels("PAR", "2026-05-15", "2026-05-20", 2)
```

---

## Case Insensitive

All variations work:
- `"Toronto"` → `YYZ`
- `"toronto"` → `YYZ`
- `"TORONTO"` → `YYZ`
- `"ToRoNtO"` → `YYZ`

---

## Unknown Cities

If city not in database:
- Returns **uppercase** version of input
- Example: `"RandomCity"` → `"RANDOMCITY"`
- API will handle it (may return no results)

---

## Testing

```bash
# Test city mapping
python scripts/test_city_mapping.py

# Test with real APIs
curl -X POST "http://localhost:8000/flights/search" \
  -H "Content-Type: application/json" \
  -d '{
    "origin": "Toronto",
    "destination": "Dubai",
    "date": "2026-05-15"
  }'
```

---

## Adding New Cities

Edit `app/utils/city_mapper.py`:

```python
CITY_TO_IATA = {
    # Add new city
    "your city": "CODE",
}

CITY_TO_HOTELBEDS = {
    # Add if different from IATA
    "your city": "CODE",
}
```

---

## API Examples

### Before (Required Codes)
```json
{
  "origin": "YYZ",
  "destination": "DXB"
}
```

### After (Accepts City Names)
```json
{
  "origin": "Toronto",
  "destination": "Dubai"
}
```

Both work! System handles conversion automatically.

---

## Benefits

✅ **User-Friendly**: Users don't need to know IATA codes  
✅ **Flexible**: Accepts city names or codes  
✅ **Case-Insensitive**: Works with any capitalization  
✅ **80+ Cities**: Major global destinations covered  
✅ **Extensible**: Easy to add new cities  

---

## Files Modified

- `app/utils/city_mapper.py` - Mapping logic
- `app/api/routes/flights.py` - Auto-convert origin/destination
- `app/api/routes/hotels.py` - Auto-convert destination
- `scripts/test_city_mapping.py` - Test suite
