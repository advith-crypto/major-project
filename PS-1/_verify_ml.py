import requests
import json

BASE_URL = "http://localhost:8001/api/recommend"

# Test cases to see if Muskmelon is still dominant
test_cases = [
    {
        "name": "Cotton Input",
        "data": {
            "N": 50, "P": 40, "K": 20, "ph": 6.5,
            "soil_type": "Black Soil", "season": "Kharif",
            "water_level_index": 5.0, "latitude": 21.1, "longitude": 79.1
        }
    },
    {
        "name": "Rice Input",
        "data": {
            "N": 80, "P": 40, "K": 40, "ph": 6.0,
            "soil_type": "clayey", "season": "Kharif",
            "water_level_index": 9.0, "latitude": 17.3, "longitude": 78.4
        }
    }
]

print("=== ML RECOMMENDATION VERIFICATION ===")

for tc in test_cases:
    print(f"\nTesting: {tc['name']}")
    try:
        response = requests.post(BASE_URL, json=tc['data'])
        if response.status_code == 200:
            result = response.json()
            winner = result.get("winner", "Unknown")
            score = result.get("winner_score", 0)
            print(f"✅ SUCCESS")
            print(f"Winner: {winner.upper()} (Score: {score:.3f})")
            
            # Print top 4
            print("Ranking:")
            for item in result.get("final_ranking", [])[:4]:
                 print(f" - {item['crop']}: {item['final_score']:.3f} (RF: {item['rf_score']:.3f})")
        else:
            print(f"❌ FAILED: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"❌ ERROR: {e}")
