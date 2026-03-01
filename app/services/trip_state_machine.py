# app/services/trip_state_machine.py
# Agentic trip planning state machine

from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from datetime import datetime

class TripState(Enum):
    DESTINATION = "destination"
    DATES = "dates"
    TRAVELLERS = "travellers"
    BUDGET = "budget"
    PREFERENCES = "preferences"
    PACKAGE_GENERATION = "package_generation"
    PACKAGE_SELECTION = "package_selection"
    PERSONALIZATION_FLIGHTS = "personalization_flights"
    PERSONALIZATION_HOTELS = "personalization_hotels"
    PERSONALIZATION_TRANSPORT = "personalization_transport"
    PERSONALIZATION_ACTIVITIES = "personalization_activities"
    PERSONALIZATION_ESIM = "personalization_esim"
    PERSONALIZATION_CURRENCY = "personalization_currency"
    PERSONALIZATION_INSURANCE = "personalization_insurance"
    COMPLIANCE_VISA = "compliance_visa"
    REVIEW_SUMMARY = "review_summary"
    PAYMENT = "payment"
    TRIP_ACTIVATED = "trip_activated"

@dataclass
class TripIntent:
    origin: Optional[str] = None
    origin_city: Optional[str] = None
    destination: Optional[str] = None
    destination_city: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    travellers: Optional[int] = None
    budget_min: Optional[float] = None
    budget_max: Optional[float] = None
    preferences: Dict[str, Any] = field(default_factory=dict)
    purpose: Optional[str] = None
    
@dataclass
class PackageOption:
    id: str
    tier: str  # "Smart Saver", "Comfort", "Premium"
    flight: Dict[str, Any]
    hotel: Dict[str, Any]
    transport: Dict[str, Any]
    visa: Dict[str, Any]
    total_price: float
    currency: str = "USD"
    
@dataclass
class TripSession:
    state: TripState = TripState.DESTINATION
    intent: TripIntent = field(default_factory=TripIntent)
    packages: List[PackageOption] = field(default_factory=list)
    selected_package: Optional[PackageOption] = None
    personalization: Dict[str, Any] = field(default_factory=dict)
    history: List[str] = field(default_factory=list)
    
    def add_message(self, msg: str):
        self.history.append(msg)
