# Agentic Trip Planning Mode - Implementation Guide

## Overview
New **voice-first, conversational trip planning** mode that follows the state machine pattern with minimal user input.

## New WebSocket Endpoint
```
ws://localhost:8000/ws/agentic
```

## State Machine Flow

```
DESTINATION → DATES → TRAVELLERS → BUDGET → PREFERENCES
    ↓
PACKAGE_GENERATION (Auto-builds 3 options)
    ↓
PACKAGE_SELECTION
    ↓
PERSONALIZATION (Flights → Hotels → Transport → Activities → eSIM → Currency → Insurance)
    ↓
COMPLIANCE_VISA (Auto-detected)
    ↓
REVIEW_SUMMARY
    ↓
TRIP_ACTIVATED
```

## Example Conversation

**User**: "Going from Canada to Saudi"

**Zoop**: "Nice. When are you thinking of traveling?"

**User**: "March 10 to March 20"

**Zoop**: "How many travellers?"

**User**: "2"

**Zoop**: "What budget range should I plan around?"

**User**: "5 to 7 thousand"

**Zoop**: "Any specific preferences? Business class? 5-star? Family-friendly?"

**User**: "No"

**Zoop**: "Got it. I'm building your trip."

*[Auto-generates 3 packages]*

**Zoop**: 
```
Here are three curated options:

Option 1 — Smart Saver
• Economy
• 4★ Hotel
• Airport transfer
• Visa guidance
• Total: $5,000

Option 2 — Comfort
• Premium Economy
• 5★ Hotel
• Private transfer
• Fast-track visa
• Total: $7,000

Option 3 — Premium
• Business Class
• Luxury Hotel
• Chauffeur
• Concierge
• Total: $15,000

Which feels right?
```

**User**: "Option 2"

**Zoop**: "Great choice. Let's personalize it. Let's start by confirming flights. Window or aisle? Any other preferences?"

*[Continues through personalization steps]*

## Key Features

### 1. Smart Inference
- Extracts origin/destination from natural language
- Auto-detects visa requirements
- Suggests defaults based on context

### 2. One Question at a Time
- Never stacks multiple questions
- Linear, conversational flow

### 3. Real-Time Package Generation
- Fetches live flights, hotels, rides
- Creates 3 tiered options automatically
- Shows pricing based on real API data

### 4. Minimal Input
- Target: 6-8 user inputs total
- Auto-skips if data exists

### 5. Budget Flexibility
- If user exceeds budget with preferences, system notifies
- Adjusts pricing dynamically

## Architecture

### Core Files
```
app/services/trip_state_machine.py    # State definitions
app/services/agentic_trip_planner.py  # Orchestrator
app/api/websocket/agentic_gateway.py  # WebSocket handler
```

### State Management
Each session maintains:
- Current state
- Trip intent (origin, destination, dates, etc.)
- Generated packages
- Selected package
- Personalization choices

## Integration with Existing APIs

Uses existing real-time integrations:
- `get_flights()` - Duffel/Amadeus
- `get_hotels()` - Hotelbeds/Amadeus
- `get_ride_options()` - Hotelbeds/Amadeus

## Testing

Connect via WebSocket:
```javascript
const ws = new WebSocket('ws://localhost:8000/ws/agentic');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log(data.event, data.payload);
};

ws.send(JSON.stringify({
  text: "Going from Toronto to Jeddah"
}));
```

## Next Steps

1. **Add AI extraction** - Improve date/location parsing
2. **Add user profiles** - Pull saved preferences
3. **Add price monitoring** - Post-booking alerts
4. **Add disruption handling** - Auto-rebooking
5. **Add voice synthesis** - TTS for responses

## Comparison: Old vs New

### Old Mode (`/ws/travel`)
- Intent-based routing
- Manual step progression
- Requires explicit confirmations
- More verbose

### New Mode (`/ws/agentic`)
- State machine driven
- Auto-progression
- Minimal confirmations
- Conversational, concise

## Voice Tone Guidelines

✅ **Do**:
- "Nice. When are you thinking of traveling?"
- "Got it. I'm building your trip."
- "Which feels right?"

❌ **Don't**:
- "Please provide your travel dates"
- "Kindly confirm your preferences"
- "Enter details below"

## Production Readiness

- ✅ Real-time API integration
- ✅ Error handling
- ✅ Session management
- ⏳ User profile integration (future)
- ⏳ Payment processing (future)
- ⏳ Post-booking monitoring (future)
