# app/utils/city_mapper.py
# Maps city names to IATA airport codes and Hotelbeds destination codes

CITY_TO_IATA = {
    # North America
    "toronto": "YYZ",
    "new york": "NYC",
    "new york city": "NYC",
    "los angeles": "LAX",
    "chicago": "ORD",
    "miami": "MIA",
    "san francisco": "SFO",
    "boston": "BOS",
    "washington": "IAD",
    "seattle": "SEA",
    "las vegas": "LAS",
    "vancouver": "YVR",
    "montreal": "YUL",
    
    # Europe
    "london": "LON",
    "paris": "PAR",
    "madrid": "MAD",
    "barcelona": "BCN",
    "rome": "ROM",
    "milan": "MIL",
    "amsterdam": "AMS",
    "berlin": "BER",
    "munich": "MUC",
    "vienna": "VIE",
    "zurich": "ZRH",
    "geneva": "GVA",
    "brussels": "BRU",
    "lisbon": "LIS",
    "dublin": "DUB",
    "athens": "ATH",
    "istanbul": "IST",
    "moscow": "MOW",
    
    # Middle East
    "dubai": "DXB",
    "abu dhabi": "AUH",
    "doha": "DOH",
    "riyadh": "RUH",
    "jeddah": "JED",
    "mecca": "QCA", # Mecca's actual nearest airport is JED or TAIF, but QCA is a railway code. Will route accordingly.
    "makkah": "QCA",
    "medina": "MED",
    "madinah": "MED",
    "dammam": "DMM",
    "khobar": "DMM", # Handled via Dammam airport
    "dhahran": "DHA",
    "taif": "TIF",
    "tabuk": "TUU",
    "abha": "AHB",
    "al ula": "ULH",
    "jizan": "GIZ",
    "najran": "EAM",
    "hail": "HAS",
    "jubail": "DMM", # Uses Dammam
    "yanbu": "YNB",
    "kuwait": "KWI",
    "muscat": "MCT",
    "beirut": "BEY",
    "amman": "AMM",
    "tel aviv": "TLV",
    "cairo": "CAI",
    
    # Asia
    "tokyo": "TYO",
    "osaka": "OSA",
    "seoul": "SEL",
    "beijing": "BJS",
    "shanghai": "SHA",
    "hong kong": "HKG",
    "singapore": "SIN",
    "bangkok": "BKK",
    "kuala lumpur": "KUL",
    "jakarta": "JKT",
    "manila": "MNL",
    "delhi": "DEL",
    "mumbai": "BOM",
    "bangalore": "BLR",
    "chennai": "MAA",
    "hyderabad": "HYD",
    "kolkata": "CCU",
    
    # Australia & Oceania
    "sydney": "SYD",
    "melbourne": "MEL",
    "brisbane": "BNE",
    "perth": "PER",
    "auckland": "AKL",
    
    # South America
    "sao paulo": "SAO",
    "rio de janeiro": "RIO",
    "buenos aires": "BUE",
    "santiago": "SCL",
    "lima": "LIM",
    "bogota": "BOG",
    
    # Africa
    "johannesburg": "JNB",
    "cape town": "CPT",
    "nairobi": "NBO",
    "lagos": "LOS",
    "casablanca": "CAS",
}

# Hotelbeds uses different codes sometimes
CITY_TO_HOTELBEDS = {
    "paris": "PAR",
    "dubai": "DXB",
    "london": "LON",
    "new york": "NYC",
    "tokyo": "TYO",
    "singapore": "SIN",
    "bangkok": "BKK",
    "istanbul": "IST",
    "barcelona": "BCN",
    "rome": "ROM",
    "madrid": "MAD",
    "amsterdam": "AMS",
    "mumbai": "BOM",
    "delhi": "DEL",
    "sydney": "SYD",
    "toronto": "YTO",
    "los angeles": "LAX",
    "miami": "MIA",
    "hong kong": "HKG",
    "seoul": "SEL",
    "riyadh": "RUH",
    "jeddah": "JED",
    "mecca": "MAK",
    "makkah": "MAK",
    "medina": "MED",
    "madinah": "MED",
    "dammam": "DMM",
    "khobar": "KHO",
    "dhahran": "DHA",
    "taif": "TIF",
    "tabuk": "TUU",
    "abha": "AHB",
    "al ula": "ULH",
    # Add more as needed
}

def normalize_city_name(city: str) -> str:
    """Normalize city name for lookup."""
    return city.lower().strip()

def get_iata_code(city_name: str) -> str:
    """
    Convert city name to IATA airport code.
    Returns the code if found, otherwise returns the original input (uppercase).
    """
    normalized = normalize_city_name(city_name)
    return CITY_TO_IATA.get(normalized, city_name.upper())

def get_hotelbeds_code(city_name: str) -> str:
    """
    Convert city name to Hotelbeds destination code.
    Returns the code if found, otherwise tries IATA, then returns original (uppercase).
    """
    normalized = normalize_city_name(city_name)
    
    # Try Hotelbeds-specific mapping first
    if normalized in CITY_TO_HOTELBEDS:
        return CITY_TO_HOTELBEDS[normalized]
    
    # Fallback to IATA
    if normalized in CITY_TO_IATA:
        return CITY_TO_IATA[normalized]
    
    # Return uppercase original
    return city_name.upper()

def is_valid_city(city_name: str) -> bool:
    """Check if city name is in our database."""
    normalized = normalize_city_name(city_name)
    return normalized in CITY_TO_IATA or normalized in CITY_TO_HOTELBEDS
