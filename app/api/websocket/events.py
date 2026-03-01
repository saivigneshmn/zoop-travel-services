# app/api/websocket/events.py
# Standardized WebSocket event types constants.

TEXT = "text"        # Plain text message
VOICE = "voice"      # Base64-encoded audio payload
TYPING = "typing"    # Typing indicator
BOOKING = "booking"  # Booking / confirmation payload
ERROR = "error"      # Error message 
