# Zoop AI Travel Assistant - Developer Documentation

---

## Project Overview

**Zoop AI Travel Assistant** is a backend application designed to provide real-time travel booking assistance for flights, hotels, and activities using AI-powered chat over WebSockets.

**Purpose:**

* Provide a conversational AI assistant for trip planning.
* Deliver flight, hotel, and activity recommendations.
* Integrate seamlessly with a frontend (e.g., Flutter).

**Scope:**

* Real-time AI chat over WebSockets.
* Travel search APIs integration (Flights, Hotels, Activities).
* Text-to-Speech (TTS) and Speech-to-Text (STT) support.
* Session management with multi-step booking flows.

**Architecture Overview:**

```
+-----------------+         +------------------+         +------------------+
|   Frontend UI   | <-----> | WebSocket Server | <-----> | AI & Travel APIs |
| (Flutter/React) |         |  (FastAPI App)   |         | (Flights/Hotels/ |
|                 |         |                  |         | Activities)      |
+-----------------+         +------------------+         +------------------+
```

Key Modules:

* `websocket`: Real-time chat and session management.
* `ai_assistance`: AI services for intent detection, response generation, and voice.
* `travel_modules`: Modules handling flights, hotels, and activities.
* `core`: Centralized settings and configuration.

---

## Setup Instructions

**Step 1: Clone the repository**

```bash
git clone <repo-url>
cd zoop-ai-travel-assistant
```

**Step 2: Setup Python environment**

```bash
python -m venv venv
source venv/bin/activate   # Linux/Mac
venv\Scripts\activate      # Windows
pip install --upgrade pip
```

**Step 3: Install dependencies**

```bash
pip install -r requirements.txt
```

**Step 4: Environment variables**

* Copy `.env.example` to `.env`
* Fill in API keys and endpoints:

```
OPENAI_API_KEY=<your_openai_key>
OPENROUTER_API_KEY=<your_openrouter_key>
ELEVENLABS_API_KEY=<your_elevenlabs_key>
ELEVENLABS_VOICE_ID=<voice_id>
FLIGHTS_BASE_URL=<flights_api_url>
HOTELS_BASE_URL=<hotels_api_url>
ACTIVITIES_BASE_URL=<activities_api_url>
```

**Step 5: Run the app locally**

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

* Health check: [http://localhost:8000/](http://localhost:8000/)

---

## Code Structure

| Folder/File            | Description                                                                          |
| ---------------------- | ------------------------------------------------------------------------------------ |
| `app/main.py`          | FastAPI app initialization, router inclusion, health endpoint                        |
| `app/core/settings.py` | Centralized configuration using Pydantic                                             |
| `app/websocket/`       | WebSocket gateway, session state, event definitions, typing indicator, service logic |
| `app/ai_assistance/`   | AI handling: intent detection, response generation, TTS/STT helpers                  |
| `app/travel_modules/`  | Flights, Hotels, Activities API integration                                          |
| `app/utils/audio.py`   | Audio helpers for TTS/STT streaming                                                  |

**Important files in `websocket/`:**

* `gateway.py`: Accepts WebSocket connections and routes messages.
* `state.py`: Session management with async-safe locking.
* `dtos.py`: Pydantic models for incoming/outgoing messages.
* `events.py`: Standard event names (`TEXT`, `VOICE`, `TYPING`, `BOOKING`, `ERROR`).
* `service.py`: Main handler orchestrating AI and travel module calls.
* `typing.py`: Sends typing indicators to clients.

---

## WebSocket Module

### Establishing Connections

* Endpoint: `/ws/travel`
* Example:

```python
import websockets
async with websockets.connect('ws://localhost:8000/ws/travel') as ws:
    await ws.send(json.dumps({'text': 'I want to book a flight to Paris'}))
```

### Message Payloads

**Incoming (`WSIncoming`)**:

```json
{
  "text": "I want to fly to Paris",
  "audio": "<base64_audio_string>"
}
```

**Outgoing (`WSOutgoing`)**:

```json
{
  "event": "text",   // TEXT, VOICE, TYPING, BOOKING, ERROR
  "payload": "Response from AI or API"
}
```

### JWT Tokens

* JWT is optional but recommended.
* Token can be attached in headers during WebSocket handshake.
* `chat_id` is generated per connection and linked to session state.

### Chat ID & Session

* Each client receives a unique `session_id`.
* Session stores: `history`, `step`, `flight`, `hotel`, `activities`.
* Steps: `destination` → `flight` → `hotel` → `activity` → `booking`.

### Supported Events

| Event     | Payload      | Description             |
| --------- | ------------ | ----------------------- |
| `TEXT`    | string       | AI response message     |
| `VOICE`   | base64 audio | AI TTS response         |
| `TYPING`  | boolean      | Typing indicator on/off |
| `BOOKING` | object       | Final booking summary   |
| `ERROR`   | string       | Error message           |

### Example Flow

**Client Request:**

```json
{ "text": "I want to fly to Paris" }
```

**Server Response:**

```json
{ "event": "typing", "payload": true }
{ "event": "text", "payload": "Here are some flight options to Paris." }
{ "event": "voice", "payload": "<base64_audio_string>" }
```

**Audio Handling:**

* Format: Base64-encoded audio.
* TTS is optional and controlled by `VOICE_ENABLED`.
* STT accepts Base64 audio and converts to text.

---

## Modules: Flights, Hotels, Activities

### Flights Module (`travel_modules/flights.py`)

**Function:** `get_flights(query: str) -> List[Dict]`

* Fetches flight offers.
* Returns normalized list.
* Example:

```python
flights = await get_flights("Paris")
print(flights)
```

**Response Sample:**

```json
[
  {"origin": "London", "destination": "Paris", "departure_date": "2026-01-06", "cabin_class": "Economy", "price": 200}
]
```

### Hotels Module (`travel_modules/hotels.py`)

**Function:** `get_hotels(destination, check_in, check_out, guests, rooms, limit)`

* Fetches hotels or returns mock data if API fails.
* Example:

```python
hotels = await get_hotels("Paris", "2026-01-06", "2026-01-10")
```

**Response Sample:**

```json
[{"name": "Hotel Paris Central", "check_in": "2026-01-06", "check_out": "2026-01-10", "price_per_night": 150, "rating": 4.5}]
```

### Activities Module (`travel_modules/activities.py`)

**Function:** `get_activities(destination_id, start_date, end_date, limit)`

* Fetches activities or returns mock activities.
* Example:

```python
activities = await get_activities("684", "2026-01-06", "2026-01-10")
```

**Response Sample:**

```json
[{"name": "Eiffel Tower Guided Tour", "duration": "2 hours", "price": 50}]
```

---

## Integration with Frontend

* Connect to `/ws/travel` using WebSocket client.
* Send `WSIncoming` JSON messages.
* Handle `WSOutgoing` events for text, audio, typing, booking, and error.
* Example Flutter integration uses `web_socket_channel`:

```dart
final channel = WebSocketChannel.connect(Uri.parse('ws://localhost:8000/ws/travel'));
channel.sink.add(jsonEncode({'text': 'I want to fly to Paris'}));
channel.stream.listen((event) { print(event); });
```

---

## Error Handling

* Errors sent via `ERROR` event.
* Examples:

  * Missing input → `{ "event": "error", "payload": "No input received" }`
  * TTS failure → `{ "event": "error", "payload": "TTS failed." }`
* Debugging: check logs, API connectivity, and session states.

---

## Logging & Monitoring

* Logs written using Python `logging` and `loguru`.
* Levels: `INFO`, `WARNING`, `ERROR`.
* Example:

```text
[Flights] API returned 3 offers for query 'Paris'
[travel_service] Sending AI response
```

* Monitor WebSocket session creation and deletion.

---

## Advanced Details

* **SessionManager:** Async-safe per-client session management.
* **AIService:** Handles primary (OpenAI) and fallback (OpenRouter) LLM responses.
* **Intent Detection:** Uses keywords to classify user input (flight, hotel, activity, confirm, chat).
* **VoiceService:** STT/TTS abstraction with ElevenLabs.
* **Fallbacks:** Default/mock data ensures booking JSON never empty.

---

## Best Practices & Tips

* Always validate environment variables.
* Use unique `session_id` per WebSocket client.
* Keep TTS optional to reduce API costs.
* Wrap external API calls in try/except.
* Maintain consistent event names across frontend and backend.
* Always test with mock data in sandbox mode.

---

## Glossary & References

| Term                 | Description                                                    |
| -------------------- | -------------------------------------------------------------- |
| WebSocket            | Full-duplex communication channel over a single TCP connection |
| Payload              | JSON data sent/received over WebSocket                         |
| chat_id / session_id | Unique identifier for a client session                         |
| JWT Token            | JSON Web Token for authentication                              |
| TTS                  | Text-to-Speech                                                 |
| STT                  | Speech-to-Text                                                 |
| Intent               | Detected user action (flight, hotel, activity, confirm)        |
| Booking Summary      | Final compiled data of flight, hotel, activities               |

---

## FAQ

**Q: How do I reset a session?**

* The backend automatically resets when a new destination is detected.
* Can also call `session_manager.reset(session_id)` manually.

**Q: Can I disable voice?**

* Yes, set `VOICE_ENABLED=false` in `.env`.

**Q: What happens if API fails?**

* Mock/default data is returned to ensure AI responses remain meaningful.

**Q: How to add new intents?**

* Update `INTENT_KEYWORDS` in `intent_service.py`.

**Q: How to debug AI responses?**

* Check logs under `ai_service` logger.
* Enable verbose logging if needed.

**Q: How to integrate with Flutter?**

* Use `web_socket_channel` or similar library.
* Follow event types for sending/receiving JSON.

---
