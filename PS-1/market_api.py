import requests
import json
from typing import Dict, List, Optional
from datetime import datetime

# data.gov.in API Key provided by user
API_KEY = "579b464db66ec23bdd00000174914d59b46245e37f67ea2541780526"
BASE_URL = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"

# Cache structure: { "Telangana|Warangal|None": { "timestamp": datetime, "data": [...] } }
# Cache TTL: 30 minutes to keep data fresh
_price_cache = {}
CACHE_TTL_SECONDS = 1800  # 30 minutes

def get_live_market_prices(state: str, district: str = None, market: str = None) -> List[Dict]:
    """
    Fetch daily crop prices from data.gov.in
    Returns all available crop records for the given state/district/market.
    """
    cache_key = f"{state}|{district or ''}|{market or ''}"
    now = datetime.now()
    
    # Check cache
    if cache_key in _price_cache:
        entry = _price_cache[cache_key]
        age = (now - entry['timestamp']).total_seconds()
        if age < CACHE_TTL_SECONDS and len(entry['data']) > 0:
            return entry['data']

    params = {
        "api-key": API_KEY,
        "format": "json",
        "limit": 500,
        "filters[state]": state
    }
    
    if district:
        params["filters[district]"] = district
    if market:
        params["filters[market]"] = market

    try:
        response = requests.get(BASE_URL, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
        
        records = data.get("records", [])
        total = data.get("total", len(records))
        
        print(f"[Market API] {state}/{district}: fetched {len(records)}/{total} records")
        
        _price_cache[cache_key] = {
            "timestamp": now,
            "data": records
        }
        return records
    except Exception as e:
        print(f"[Market API] Error fetching prices: {e}")
        return []

def get_available_filters(state: str = None):
    """
    Fetch unique districts/markets from a sample of records.
    """
    records = get_live_market_prices(state) if state else []
    districts = sorted(list(set(r['district'] for r in records)))
    markets = sorted(list(set(r['market'] for r in records)))
    return districts, markets

# District cache: { "Telangana": { "timestamp": ..., "districts": [...] } }
_district_cache = {}

def get_districts_for_state(state: str) -> List[str]:
    """
    Fetch ALL unique districts for a state by paginating through the API.
    Cached for 1 hour since district lists don't change often.
    """
    now = datetime.now()
    
    if state in _district_cache:
        entry = _district_cache[state]
        if (now - entry['timestamp']).total_seconds() < 3600:
            return entry['districts']
    
    all_districts = set()
    offset = 0
    limit = 1000
    
    try:
        # Single large request to get as many records as possible
        response = requests.get(BASE_URL, params={
            "api-key": API_KEY,
            "format": "json",
            "limit": limit,
            "offset": offset,
            "filters[state]": state
        }, timeout=20)
        response.raise_for_status()
        data = response.json()
        
        records = data.get("records", [])
        total = int(data.get("total", 0))
        
        for r in records:
            all_districts.add(r.get("district", ""))
        
        # If there are more records, paginate
        while len(records) >= limit and offset + limit < total:
            offset += limit
            response = requests.get(BASE_URL, params={
                "api-key": API_KEY,
                "format": "json",
                "limit": limit,
                "offset": offset,
                "filters[state]": state
            }, timeout=20)
            response.raise_for_status()
            data = response.json()
            records = data.get("records", [])
            for r in records:
                all_districts.add(r.get("district", ""))
        
        sorted_districts = sorted([d for d in all_districts if d])
        print(f"[Market API] Found {len(sorted_districts)} districts for {state} (total records: {total})")
        
        _district_cache[state] = {
            "timestamp": now,
            "districts": sorted_districts
        }
        return sorted_districts
        
    except Exception as e:
        print(f"[Market API] Error fetching districts for {state}: {e}")
        # Fallback: use whatever we can get from cached price data
        records = get_live_market_prices(state)
        return sorted(list(set(r['district'] for r in records)))

