# How City Name Mapping Works - Visual Guide

## Before (Without Mapping) ❌

```
User Input: "Toronto" → API: "Toronto" → Duffel API: ERROR (needs YYZ)
User Input: "Paris" → API: "Paris" → Hotelbeds API: ERROR (needs PAR)
```

**Result**: APIs fail because they don't understand city names

---

## After (With Mapping) ✅

```
User Input: "Toronto" 
    ↓
City Mapper: "Toronto" → "YYZ"
    ↓
Duffel API: "YYZ" → SUCCESS ✅
```

```
User Input: "Paris"
    ↓
City Mapper: "Paris" → "PAR"
    ↓
Hotelbeds API: "PAR" → SUCCESS ✅
```

---

## Real Example

### Flights Search

**User Request**:
```json
POST /flights/search
{
  "origin": "Toronto",
  "destination": "Dubai",
  "date": "2026-05-15"
}
```

**What Happens Behind the Scenes**:
```
1. API receives: origin="Toronto", destination="Dubai"
2. City Mapper converts:
   - "Toronto" → "YYZ"
   - "Dubai" → "DXB"
3. Calls Duffel API: get_flights("YYZ", "DXB", "2026-05-15")
4. Returns real flight data ✅
```

---

### Hotels Search

**User Request**:
```json
POST /hotels/search
{
  "destination": "Paris",
  "check_in": "2026-05-15",
  "check_out": "2026-05-20",
  "guests": 2
}
```

**What Happens Behind the Scenes**:
```
1. API receives: destination="Paris"
2. City Mapper converts: "Paris" → "PAR"
3. Calls Hotelbeds API: get_hotels("PAR", "2026-05-15", "2026-05-20", 2)
4. Returns real hotel data ✅
```

---

## Supported Input Formats

All these work:
```
"Toronto" → YYZ ✅
"toronto" → YYZ ✅
"TORONTO" → YYZ ✅
"ToRoNtO" → YYZ ✅
```

---

## 80+ Cities Supported

### Popular Routes

| User Enters | Converts To | API |
|-------------|-------------|-----|
| Toronto | YYZ | Flights |
| Dubai | DXB | Flights/Hotels |
| Paris | PAR | Flights/Hotels |
| London | LON | Flights/Hotels |
| New York | NYC | Flights/Hotels |
| Tokyo | TYO | Flights/Hotels |
| Mumbai | BOM | Flights/Hotels |
| Singapore | SIN | Flights/Hotels |

---

## Testing

```bash
# Test the mapping
python scripts/test_city_mapping.py

# Test with real API
curl -X POST "http://localhost:8000/flights/search" \
  -H "Content-Type: application/json" \
  -d '{
    "origin": "Toronto",
    "destination": "Dubai",
    "date": "2026-05-15"
  }'
```

---

## Summary

✅ **Users enter city names** (Toronto, Paris, Dubai)  
✅ **System converts to codes** (YYZ, PAR, DXB)  
✅ **APIs work perfectly** with correct codes  
✅ **No user confusion** about IATA codes  
✅ **80+ cities supported** worldwide  

**Your users never need to know what an IATA code is!** 🎉
