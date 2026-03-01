#!/usr/bin/env python3
# scripts/test_city_mapping.py
# Test city name to code mapping

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.utils.city_mapper import get_iata_code, get_hotelbeds_code, is_valid_city

def test_city_mapping():
    print("\n" + "="*60)
    print("TESTING CITY NAME MAPPING")
    print("="*60)
    
    test_cases = [
        # (user_input, expected_iata, expected_hotelbeds)
        ("Toronto", "YYZ", "YTO"),
        ("toronto", "YYZ", "YTO"),
        ("TORONTO", "YYZ", "YTO"),
        ("Paris", "PAR", "PAR"),
        ("Dubai", "DXB", "DXB"),
        ("New York", "NYC", "NYC"),
        ("Mumbai", "BOM", "BOM"),
        ("London", "LON", "LON"),
        ("Tokyo", "TYO", "TYO"),
        ("Jeddah", "JED", "JED"),
    ]
    
    print("\nTesting City Name -> IATA Code Conversion:")
    print("-" * 60)
    
    all_passed = True
    for city, expected_iata, expected_hotelbeds in test_cases:
        iata = get_iata_code(city)
        hotelbeds = get_hotelbeds_code(city)
        valid = is_valid_city(city)
        
        iata_match = iata == expected_iata
        hotelbeds_match = hotelbeds == expected_hotelbeds
        
        status = "PASS" if (iata_match and hotelbeds_match and valid) else "FAIL"
        
        print(f"{status} '{city}' -> IATA: {iata} (expected {expected_iata}), "
              f"Hotelbeds: {hotelbeds} (expected {expected_hotelbeds}), "
              f"Valid: {valid}")
        
        if not (iata_match and hotelbeds_match and valid):
            all_passed = False
    
    print("\n" + "="*60)
    
    # Test unknown cities
    print("\nTesting Unknown Cities (should return uppercase):")
    print("-" * 60)
    
    unknown_cities = ["RandomCity", "UnknownPlace"]
    for city in unknown_cities:
        iata = get_iata_code(city)
        valid = is_valid_city(city)
        print(f"'{city}' -> {iata}, Valid: {valid}")
    
    print("\n" + "="*60)
    
    if all_passed:
        print("All city mapping tests passed!")
        return 0
    else:
        print("Some tests failed!")
        return 1

if __name__ == "__main__":
    exit_code = test_city_mapping()
    sys.exit(exit_code)
