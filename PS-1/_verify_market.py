import requests

BASE_URL = "http://localhost:8000/api/market/live-prices"

def test_market_api():
    params = {
        "state": "Telangana",
        "district": "Warangal"
    }
    print(f"Testing Market API for {params['state']} - {params['district']}...")
    try:
        response = requests.get(BASE_URL, params=params)
        if response.status_code == 200:
            data = response.json()
            records = data.get("records", [])
            print(f"✅ SUCCESS: Found {len(records)} records")
            if records:
                print("First record sample:")
                r = records[0]
                print(f" - Commodity: {r['commodity']}")
                print(f" - Market: {r['market']}")
                print(f" - Modal Price: ₹{r['modal_price']}")
        else:
            print(f"❌ FAILED: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"❌ ERROR: {e}")

if __name__ == "__main__":
    test_market_api()
