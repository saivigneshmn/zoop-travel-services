# app/integrations/ai/intent_parser.py
# Intent detection logic mapping user text to actions (flight, hotel, etc).

from typing import Dict, List, Optional

# --------------------------------------------------
# Intent keyword registry
# --------------------------------------------------
INTENT_KEYWORDS: Dict[str, List[str]] = {
    "flight": [
        "flight", "fly", "plane", "airline", "ticket",
        "departure", "boarding", "take off", "air travel",
        "fly to", "fly from", "flight to", "flight from",
        "i want to go to", "i want to travel to", "travel to", "depart from"
    ],
    "hotel": [
        "hotel", "stay", "room", "accommodation",
        "resort", "lodge", "inn", "check in", "check-in"
    ],
    "activity": [
        "activity", "activities", "tour", "tours",
        "things to do", "excursion", "sightseeing",
        "entertainment", "experience"
    ],
    "confirm": [
        "confirm", "book", "finalize", "done",
        "yes", "okay", "ok", "ready", "proceed"
    ],
    "ride": [
        "ride", "cab", "taxi", "uber", "lyft", "transport",
        "transfer", "shuttle", "pick up", "drop off"
    ],
}


# --------------------------------------------------
# Core intent detection
# --------------------------------------------------
def detect_intent(text: str) -> str:
    if not text:
        return "chat"

    normalized = text.strip().lower()

    if normalized in {"ok", "okay", "yes", "confirm", "done"}:
        return "confirm"

    # Priority order: Check specific services first, then generic feedback/confirmation
    priority_order = ["ride", "flight", "hotel", "activity", "confirm"]
    
    for intent in priority_order:
        keywords = INTENT_KEYWORDS.get(intent, [])
        for keyword in keywords:
            if keyword in normalized:
                return intent
                
    # Fallback to any other intents not in priority list
    for intent, keywords in INTENT_KEYWORDS.items():
        if intent not in priority_order:
            for keyword in keywords:
                if keyword in normalized:
                    return intent

    return "chat"


# --------------------------------------------------
# Extended intent detection with runtime overrides
# --------------------------------------------------
def detect_intent_with_overrides(
    text: str,
    extra_keywords: Optional[Dict[str, List[str]]] = None
) -> str:
    if not text:
        return "chat"

    combined = {k: v.copy() for k, v in INTENT_KEYWORDS.items()}
    if extra_keywords:
        for intent, words in extra_keywords.items():
            combined.setdefault(intent, []).extend(words)

    normalized = text.strip().lower()

    for intent, keywords in combined.items():
        for keyword in keywords:
            if keyword in normalized:
                return intent

    return "chat"


# --------------------------------------------------
# Utility: Detect new destination queries
# --------------------------------------------------
def is_new_destination(text: str) -> bool:
    if not text:
        return False

    normalized = text.strip().lower()

    new_dest_phrases = [
        "fly to", "fly from", "flight to", "flight from",
        "i want to go to", "i want to travel to", "travel to", "depart from",
        "change destination", "new destination", "book another flight",
        "new trip", "different city"
    ]

    return any(phrase in normalized for phrase in new_dest_phrases)
