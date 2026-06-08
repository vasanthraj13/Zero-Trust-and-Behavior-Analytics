"""GeoIP location detection and tracking."""
from typing import Dict, Optional, Tuple
from datetime import datetime, timedelta
import json

# Mock GeoIP database (in production, use MaxMind GeoLite2, IP2Location, etc.)
MOCK_GEO_DATABASE = {
    "8.8.8.8": {"country": "United States", "city": "Mountain View", "state": "CA", "lat": 37.386, "lon": -122.084, "isp": "Google"},
    "1.1.1.1": {"country": "Australia", "city": "Sydney", "state": "NSW", "lat": -33.865, "lon": 151.209, "isp": "Cloudflare"},
    "127.0.0.1": {"country": "Local", "city": "Localhost", "state": "Local", "lat": 0, "lon": 0, "isp": "Local"},
}

def get_user_ip_and_location(client_ip: str = "127.0.0.1") -> Dict:
    """Get GeoIP location data for an IP address."""
    # In production, call a real GeoIP API
    # For demo, use mock data or simple extraction
    
    if client_ip in MOCK_GEO_DATABASE:
        geo = MOCK_GEO_DATABASE[client_ip]
    else:
        # Default location for unknown IPs
        geo = {
            "country": "Unknown",
            "city": "Unknown",
            "state": "Unknown",
            "lat": 0,
            "lon": 0,
            "isp": "Unknown"
        }
    
    return {
        "ip_address": client_ip,
        "country": geo["country"],
        "city": geo["city"],
        "state": geo["state"],
        "latitude": geo["lat"],
        "longitude": geo["lon"],
        "isp": geo["isp"],
        "timestamp": datetime.utcnow().isoformat()
    }

def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two coordinates in km (Haversine formula)."""
    from math import radians, cos, sin, asin, sqrt
    
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    km = 6371 * c
    return km

def detect_impossible_travel(prev_location: Dict, current_location: Dict, time_diff_minutes: float) -> bool:
    """Detect if user traveled impossibly fast between locations.
    
    Average human travel speed:
    - Walking: ~5 km/h
    - Car: ~100 km/h
    - Plane: ~900 km/h (cruising)
    
    If distance/time exceeds ~2x plane speed, flag as impossible.
    """
    if not prev_location or not current_location:
        return False
    
    prev_lat = prev_location.get("latitude", 0)
    prev_lon = prev_location.get("longitude", 0)
    curr_lat = current_location.get("latitude", 0)
    curr_lon = current_location.get("longitude", 0)
    
    # Skip if same location
    if (prev_lat, prev_lon) == (curr_lat, curr_lon):
        return False
    
    distance_km = calculate_distance(prev_lat, prev_lon, curr_lat, curr_lon)
    time_hours = time_diff_minutes / 60 if time_diff_minutes > 0 else 24
    speed_per_hour = distance_km / time_hours if time_hours > 0 else 0
    
    # Flag if speed > 2000 km/h (physically impossible)
    return speed_per_hour > 2000

def detect_suspicious_locations(
    user_id: int,
    current_location: Dict,
    previous_locations: list
) -> Dict:
    """Detect suspicious location patterns."""
    
    suspicious_indicators = {
        "new_country": False,
        "new_city": False,
        "multiple_countries_24h": False,
        "vpn_detected": False,
        "impossible_travel": False,
        "rare_location": False,
    }
    
    if not previous_locations:
        return suspicious_indicators
    
    curr_country = current_location.get("country")
    curr_city = current_location.get("city")
    
    # Check for new country
    prev_countries = set(loc.get("country") for loc in previous_locations)
    if curr_country not in prev_countries:
        suspicious_indicators["new_country"] = True
    
    # Check for new city
    prev_cities = set(loc.get("city") for loc in previous_locations)
    if curr_city not in prev_cities:
        suspicious_indicators["new_city"] = True
    
    # Check multiple countries in 24h
    recent_cutoff = datetime.utcnow() - timedelta(hours=24)
    recent_locs = [loc for loc in previous_locations if 
                   datetime.fromisoformat(loc.get("timestamp", "")) > recent_cutoff]
    unique_countries = set(loc.get("country") for loc in recent_locs) | {curr_country}
    if len(unique_countries) >= 2:
        suspicious_indicators["multiple_countries_24h"] = True
    
    # Check for impossible travel
    if previous_locations:
        last_loc = previous_locations[-1]
        last_timestamp = datetime.fromisoformat(last_loc.get("timestamp", ""))
        time_diff = (datetime.utcnow() - last_timestamp).total_seconds() / 60
        
        if detect_impossible_travel(last_loc, current_location, time_diff):
            suspicious_indicators["impossible_travel"] = True
    
    # Check if ISP is known VPN (simplified)
    isp = current_location.get("isp", "").lower()
    if any(vpn in isp for vpn in ["vpn", "proxy", "tor", "hide", "express", "nord"]):
        suspicious_indicators["vpn_detected"] = True
    
    return suspicious_indicators

def get_location_risk_score(suspicious_indicators: Dict) -> float:
    """Calculate risk score from location indicators (0.0-1.0)."""
    risk_score = 0.0
    
    weights = {
        "new_country": 0.3,
        "new_city": 0.1,
        "multiple_countries_24h": 0.4,
        "vpn_detected": 0.25,
        "impossible_travel": 0.5,
        "rare_location": 0.25,
    }
    
    for indicator, weight in weights.items():
        if suspicious_indicators.get(indicator):
            risk_score += weight
    
    return min(1.0, risk_score)
