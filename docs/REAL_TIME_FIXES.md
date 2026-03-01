# Real-Time Data Fixes - Rides Module

## Issues Fixed

### 1. **Price = 0 Issue**
**Problem**: Amadeus API returns price in `quotation.monetaryAmount` but code was looking for `price.total`

**Fix**: Updated `amadeus_client.py` line ~75
```python
# OLD (WRONG)
total_price = float(price_info.get("total", 0))

# NEW (CORRECT)
quotation = offer.get("quotation", {})
total_price = float(quotation.get("monetaryAmount", 0))
currency = quotation.get("currencyCode", "USD")
```

---

### 2. **Luggage Capacity = 0 Issue**
**Problem**: Parsing `vehicle.luggage` incorrectly - Amadeus uses `vehicle.baggages` array

**Fix**: Updated parsing logic
```python
# OLD (WRONG)
luggage = vehicle.get("luggage", [])
large_bags = 0
for l in luggage:
    if "LARGE" in l.get("description", "").upper():
        large_bags = l.get("amount", 2)

# NEW (CORRECT)
baggages_list = vehicle.get("baggages", [])
total_bags = baggages_list[0].get("count", 0) if baggages_list else 0
```

---

### 3. **Random Images Issue**
**Problem**: Always using hardcoded Unsplash URLs instead of Amadeus-provided images

**Fix**: Prioritize real API images
```python
# NEW (CORRECT)
vehicle_image = vehicle.get("imageURL") or await get_vehicle_image(v_description)
```

---

### 4. **Hardcoded Metrics Issue**
**Problem**: `on_time_performance` and `safety_rating` calculated from hash functions
```python
# OLD (WRONG)
perf_score = 92 + (hash(offer.get("id")) % 7)
safety_rating = "Exceptional" if perf_score > 96 else "High"
```

**Fix**: REMOVED all hardcoded metrics. Only return real data from Amadeus API.

---

### 5. **Hardcoded Features Issue**
**Problem**: Always returning `["Air Conditioning", "Flight Tracking", "60 min wait time"]`

**Fix**: REMOVED hardcoded features array. Amadeus doesn't provide this in test environment.

---

### 6. **Capacity Parsing Issue**
**Problem**: Extracting seats incorrectly
```python
# OLD (WRONG)
seats = vehicle.get("seats", [4])[0]  # Returns entire object, not count

# NEW (CORRECT)
seats_list = vehicle.get("seats", [])
total_seats = seats_list[0].get("count", 0) if seats_list else 0
```

---

### 7. **Mock Data Injection in Agent Service**
**Problem**: Agent service was injecting empty arrays as "default data"
```python
# REMOVED THIS BLOCK
if not session.flight:
    session.flight = self.clean_flights(None)
if not session.hotel:
    session.hotel = self.clean_hotels(None)
if not session.activities:
    session.activities = self.clean_activities(None)
if not session.rides:
    session.rides = self.clean_rides(None)
```

---

## New Response Structure (100% Real-Time)

```json
{
  "id": "amadeus_7456551900",
  "provider": "Amadeus",
  "sub_provider": "Transfer Partner Name",
  "type": "ST Transfer",
  "category": "STANDARD",
  "code": "ST",
  "price": 45.50,
  "currency": "USD",
  "capacity": {
    "seats": 3
  },
  "luggage_capacity": 2,
  "image": "https://amadeus-provided-image-url.com/vehicle.jpg",
  "distance": {
    "value": 15.5,
    "unit": "KM"
  },
  "transfer_type": "PRIVATE",
  "start_time": "2026-05-15T14:00:00",
  "description": "ST Transfer - Private transfer by Transfer Partner Name"
}
```

---

## What's Now 100% Real-Time

✅ **Price** - From `quotation.monetaryAmount`  
✅ **Currency** - From `quotation.currencyCode`  
✅ **Vehicle Type** - From `vehicle.description`  
✅ **Category** - From `vehicle.category`  
✅ **Seats** - From `vehicle.seats[0].count`  
✅ **Luggage** - From `vehicle.baggages[0].count`  
✅ **Image** - From `vehicle.imageURL` (with fallback)  
✅ **Distance** - From `offer.distance.value`  
✅ **Provider** - From `serviceProvider.name`  
✅ **Transfer Type** - From `offer.transferType`  
✅ **Start Time** - From `offer.start.dateTime`  

---

## Removed Hardcoded Values

❌ `eta_mins` - Calculated from hash  
❌ `metrics.on_time_performance` - Fake percentage  
❌ `metrics.safety_rating` - Hardcoded "High"/"Exceptional"  
❌ `metrics.drive_controls` - Always "Human Drive Controls"  
❌ `features` - Always same 3 features  
❌ `service_level` - Hardcoded "Private Transfer (Fallback)"  
❌ Mock data injection in session  

---

## Testing

Test the API with:
```bash
curl -X POST 'https://zoop-travel-services.onrender.com/rides/search' \
  -H 'Content-Type: application/json' \
  -d '{
    "origin": "DXB Airport",
    "destination": "Burj Khalifa, Dubai",
    "date": "2026-05-15",
    "time": "14:00:00",
    "passengers": 2
  }'
```

Expected: Real prices, real capacities, real images from Amadeus API.
