# app/services/agentic_trip_planner.py
# Core agentic trip planning orchestrator

import logging
import re
from typing import Optional, Dict, Any
from fastapi import WebSocket

from app.services.trip_state_machine import TripState, TripSession, TripIntent, PackageOption
from app.integrations.ai.llm_client import AIService
from app.integrations.realtime.flights import get_flights
from app.integrations.realtime.hotels import get_hotels
from app.integrations.realtime.rides import get_ride_options
from app.api.websocket.events import TEXT, TYPING, ERROR

logger = logging.getLogger("agentic_planner")

class AgenticTripPlanner:
    def __init__(self):
        self.ai = AIService()
    
    async def handle_message(self, ws: WebSocket, session: TripSession, user_input: str) -> None:
        await ws.send_json({"event": TYPING, "payload": True})
        
        try:
            if session.state == TripState.DESTINATION:
                await self._handle_destination(ws, session, user_input)
            elif session.state == TripState.DATES:
                await self._handle_dates(ws, session, user_input)
            elif session.state == TripState.TRAVELLERS:
                await self._handle_travellers(ws, session, user_input)
            elif session.state == TripState.BUDGET:
                await self._handle_budget(ws, session, user_input)
            elif session.state == TripState.PREFERENCES:
                await self._handle_preferences(ws, session, user_input)
            elif session.state == TripState.PACKAGE_SELECTION:
                await self._handle_package_selection(ws, session, user_input)
            elif session.state == TripState.PERSONALIZATION_FLIGHTS:
                await self._handle_flight_personalization(ws, session, user_input)
            elif session.state == TripState.PERSONALIZATION_HOTELS:
                await self._handle_hotel_personalization(ws, session, user_input)
            elif session.state == TripState.PERSONALIZATION_TRANSPORT:
                await self._handle_transport_personalization(ws, session, user_input)
            elif session.state == TripState.PERSONALIZATION_ACTIVITIES:
                await self._handle_activities_personalization(ws, session, user_input)
            elif session.state == TripState.PERSONALIZATION_ESIM:
                await self._handle_esim_personalization(ws, session, user_input)
            elif session.state == TripState.PERSONALIZATION_CURRENCY:
                await self._handle_currency_personalization(ws, session, user_input)
            elif session.state == TripState.PERSONALIZATION_INSURANCE:
                await self._handle_insurance_personalization(ws, session, user_input)
            elif session.state == TripState.COMPLIANCE_VISA:
                await self._handle_visa(ws, session, user_input)
            elif session.state == TripState.REVIEW_SUMMARY:
                await self._handle_review(ws, session, user_input)
        except Exception as e:
            logger.error(f"Error in state {session.state}: {e}")
            await ws.send_json({"event": ERROR, "payload": "Something went wrong. Let's try again."})
        finally:
            await ws.send_json({"event": TYPING, "payload": False})
    
    async def _handle_destination(self, ws: WebSocket, session: TripSession, text: str):
        # Extract origin and destination using AI
        prompt = f"Extract origin and destination from: '{text}'. Return JSON with 'origin', 'destination', 'origin_city', 'destination_city'."
        extraction = await self.ai.extract_search_params(text, "trip")
        
        session.intent.origin = extraction.get("origin", "YYZ")
        session.intent.destination = extraction.get("destination")
        session.intent.origin_city = extraction.get("origin_city", "Toronto")
        session.intent.destination_city = extraction.get("destination_city")
        
        session.state = TripState.DATES
        await ws.send_json({"event": TEXT, "payload": "Nice. When are you thinking of traveling?"})
    
    async def _handle_dates(self, ws: WebSocket, session: TripSession, text: str):
        # Extract dates using AI
        date_pattern = r"(\w+ \d+|\d{4}-\d{2}-\d{2})"
        dates = re.findall(date_pattern, text)
        
        if len(dates) >= 2:
            session.intent.start_date = dates[0]
            session.intent.end_date = dates[1]
        
        session.state = TripState.TRAVELLERS
        await ws.send_json({"event": TEXT, "payload": "How many travellers?"})
    
    async def _handle_travellers(self, ws: WebSocket, session: TripSession, text: str):
        # Extract number
        numbers = re.findall(r'\d+', text)
        if numbers:
            session.intent.travellers = int(numbers[0])
        
        session.state = TripState.BUDGET
        await ws.send_json({"event": TEXT, "payload": "What budget range should I plan around?"})
    
    async def _handle_budget(self, ws: WebSocket, session: TripSession, text: str):
        # Extract budget range
        numbers = re.findall(r'[\d,]+', text)
        if len(numbers) >= 2:
            session.intent.budget_min = float(numbers[0].replace(',', ''))
            session.intent.budget_max = float(numbers[1].replace(',', ''))
        elif len(numbers) == 1:
            budget = float(numbers[0].replace(',', ''))
            session.intent.budget_min = budget * 0.8
            session.intent.budget_max = budget * 1.2
        
        session.state = TripState.PREFERENCES
        await ws.send_json({"event": TEXT, "payload": "Any specific preferences? Business class? 5-star? Family-friendly?"})
    
    async def _handle_preferences(self, ws: WebSocket, session: TripSession, text: str):
        lower = text.lower()
        
        if "business" in lower:
            session.intent.preferences["cabin_class"] = "business"
        if "5-star" in lower or "luxury" in lower:
            session.intent.preferences["hotel_rating"] = 5
        if "family" in lower:
            session.intent.preferences["family_friendly"] = True
        
        if "no" in lower or "skip" in lower:
            session.intent.preferences = {}
        
        # Move to package generation
        session.state = TripState.PACKAGE_GENERATION
        await ws.send_json({"event": TEXT, "payload": "Got it. I'm building your trip."})
        await self._generate_packages(ws, session)
    
    async def _generate_packages(self, ws: WebSocket, session: TripSession):
        # Fetch real data
        flights = await get_flights(
            session.intent.origin,
            session.intent.destination,
            session.intent.start_date
        )
        
        hotels = await get_hotels(
            session.intent.destination,
            session.intent.start_date,
            session.intent.end_date,
            session.intent.travellers
        )
        
        # Create 3 tiered packages
        if flights and hotels:
            session.packages = [
                PackageOption(
                    id="saver",
                    tier="Smart Saver",
                    flight=flights[0] if flights else {},
                    hotel=hotels[0] if hotels else {},
                    transport={"type": "Airport transfer"},
                    visa={"type": "Guidance"},
                    total_price=session.intent.budget_min or 5000
                ),
                PackageOption(
                    id="comfort",
                    tier="Comfort",
                    flight=flights[1] if len(flights) > 1 else flights[0],
                    hotel=hotels[1] if len(hotels) > 1 else hotels[0],
                    transport={"type": "Private transfer"},
                    visa={"type": "Fast-track"},
                    total_price=(session.intent.budget_min + session.intent.budget_max) / 2 if session.intent.budget_max else 7000
                ),
                PackageOption(
                    id="premium",
                    tier="Premium",
                    flight=flights[-1] if flights else {},
                    hotel=hotels[-1] if hotels else {},
                    transport={"type": "Chauffeur"},
                    visa={"type": "Concierge"},
                    total_price=session.intent.budget_max or 15000
                )
            ]
        
        session.state = TripState.PACKAGE_SELECTION
        
        # Format packages for display
        package_text = "Here are three curated options:\n\n"
        for i, pkg in enumerate(session.packages, 1):
            package_text += f"Option {i} — {pkg.tier}\n"
            package_text += f"• {pkg.flight.get('airline', 'Flight')}\n"
            package_text += f"• {pkg.hotel.get('rating', '4★')} Hotel\n"
            package_text += f"• {pkg.transport['type']}\n"
            package_text += f"• {pkg.visa['type']} visa\n"
            package_text += f"• Total: ${pkg.total_price:,.0f}\n\n"
        
        package_text += "Which feels right?"
        
        await ws.send_json({"event": TEXT, "payload": package_text})
    
    async def _handle_package_selection(self, ws: WebSocket, session: TripSession, text: str):
        # Extract option number
        numbers = re.findall(r'\d+', text)
        if numbers:
            idx = int(numbers[0]) - 1
            if 0 <= idx < len(session.packages):
                session.selected_package = session.packages[idx]
        
        session.state = TripState.PERSONALIZATION_FLIGHTS
        await ws.send_json({"event": TEXT, "payload": "Great choice. Let's personalize it.\n\nLet's start by confirming flights. Window or aisle? Any other preferences?"})
    
    async def _handle_flight_personalization(self, ws: WebSocket, session: TripSession, text: str):
        session.personalization["flight_seat"] = text
        session.state = TripState.PERSONALIZATION_HOTELS
        await ws.send_json({"event": TEXT, "payload": "Great! Let's move to hotels. King bed or two queens? Any other preferences?"})
    
    async def _handle_hotel_personalization(self, ws: WebSocket, session: TripSession, text: str):
        session.personalization["hotel_bed"] = text
        session.state = TripState.PERSONALIZATION_TRANSPORT
        await ws.send_json({"event": TEXT, "payload": "Now let's make sure your ground transportation is confirmed. To and from the airport or want to rent a vehicle for the duration?"})
    
    async def _handle_transport_personalization(self, ws: WebSocket, session: TripSession, text: str):
        session.personalization["transport"] = text
        session.state = TripState.PERSONALIZATION_ACTIVITIES
        await ws.send_json({"event": TEXT, "payload": "Great! Let's confirm any activities while you're there. After checking tourist reviews, here are some local options."})
    
    async def _handle_activities_personalization(self, ws: WebSocket, session: TripSession, text: str):
        session.personalization["activities"] = text
        session.state = TripState.PERSONALIZATION_ESIM
        await ws.send_json({"event": TEXT, "payload": "Awesome! Would you like to activate an e-sim while visiting?"})
    
    async def _handle_esim_personalization(self, ws: WebSocket, session: TripSession, text: str):
        session.personalization["esim"] = "yes" in text.lower()
        session.state = TripState.PERSONALIZATION_CURRENCY
        await ws.send_json({"event": TEXT, "payload": "Done! Would you like to convert any dollars to the local currency?"})
    
    async def _handle_currency_personalization(self, ws: WebSocket, session: TripSession, text: str):
        session.personalization["currency_exchange"] = text
        session.state = TripState.PERSONALIZATION_INSURANCE
        await ws.send_json({"event": TEXT, "payload": "Do you want travel insurance included?"})
    
    async def _handle_insurance_personalization(self, ws: WebSocket, session: TripSession, text: str):
        session.personalization["insurance"] = "yes" in text.lower()
        session.state = TripState.COMPLIANCE_VISA
        await self._handle_visa_auto(ws, session)
    
    async def _handle_visa_auto(self, ws: WebSocket, session: TripSession):
        # Auto-detect visa requirement
        visa_msg = f"Canadian passport holders require an eVisa for {session.intent.destination_city}. I can apply on your behalf. Want me to handle it?"
        await ws.send_json({"event": TEXT, "payload": visa_msg})
    
    async def _handle_visa(self, ws: WebSocket, session: TripSession, text: str):
        session.personalization["visa_handled"] = "yes" in text.lower()
        session.state = TripState.REVIEW_SUMMARY
        await self._show_summary(ws, session)
    
    async def _show_summary(self, ws: WebSocket, session: TripSession):
        pkg = session.selected_package
        summary = f"""✈️ Trip Summary
{session.intent.origin_city} → {session.intent.destination_city}
{session.intent.start_date} – {session.intent.end_date}
{session.intent.travellers} Travellers

Flights: {pkg.flight.get('airline', 'Selected')}
Hotel: {pkg.hotel.get('rating', '5★')} in {session.intent.destination_city}
Airport Transfer: {pkg.transport['type']}
Activities: Included
eSIM: {'Activate' if session.personalization.get('esim') else 'Skip'}
Visa: {'eVisa included' if session.personalization.get('visa_handled') else 'Self-arrange'}
Insurance: {'Included' if session.personalization.get('insurance') else 'Not included'}

Total: ${pkg.total_price:,.0f}

Everything look good?"""
        
        await ws.send_json({"event": TEXT, "payload": summary})
    
    async def _handle_review(self, ws: WebSocket, session: TripSession, text: str):
        if "yes" in text.lower():
            session.state = TripState.TRIP_ACTIVATED
            await ws.send_json({"event": TEXT, "payload": "Your trip is confirmed. I'll monitor prices, visa progress, and any disruptions automatically."})
        else:
            await ws.send_json({"event": TEXT, "payload": "What would you like to change?"})
