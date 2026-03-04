"""
Quick test to verify API returns explanations
"""
import requests
import json

print("Testing API endpoint...")
print("="*60)

url = "http://localhost:8000/api/recommend"
data = {
    "N": 90,
    "P": 42,
    "K": 43,
    "ph": 6.5,
    "soil_type": "Clayey",
    "season": "Kharif",
    "water_level_index": 8.9,
    "latitude": 21.1458,
    "longitude": 79.0882
}

print("\nSending request to API...")
print(f"URL: {url}")
print(f"Data: {json.dumps(data, indent=2)}")
print("\nWaiting for response (this may take 30-60 seconds)...")
print("="*60)

try:
    response = requests.post(url, json=data, timeout=120)
    
    if response.status_code == 200:
        result = response.json()
        
        print("\n✅ SUCCESS! API responded with status 200")
        print("="*60)
        
        # Check if explanations exist
        if 'explanations' in result:
            print(f"\n✅ Explanations field EXISTS in response")
            print(f"   Number of explanations: {len(result['explanations'])}")
            
            if len(result['explanations']) > 0:
                print("\n✅ Explanations are being generated!")
                print("="*60)
                
                # Show first explanation
                first_exp = result['explanations'][0]
                print(f"\nFirst Explanation (#{first_exp['rank']} - {first_exp['crop'].upper()}):")
                print(f"  Final Score: {first_exp['final_score']:.3f}")
                print(f"\n  Overall Recommendation:")
                print(f"    {first_exp['overall_recommendation'][:100]}...")
                print(f"\n  Suitability Explanation:")
                print(f"    {first_exp['suitability_explanation'][:100]}...")
                print(f"\n  Market Sentiment:")
                print(f"    {first_exp['market_sentiment_explanation'][:100]}...")
                print(f"\n  Price Trends:")
                print(f"    {first_exp['price_trend_explanation'][:100]}...")
                print(f"\n  Key Factors:")
                for key, value in first_exp['key_factors'].items():
                    print(f"    - {key}: {value}")
                
                print("\n" + "="*60)
                print("✅ EXPLANATIONS ARE WORKING CORRECTLY!")
                print("="*60)
                
                # Save full response
                with open('api_test_response.json', 'w') as f:
                    json.dump(result, f, indent=2)
                print("\n📄 Full response saved to: api_test_response.json")
                
            else:
                print("\n❌ ERROR: Explanations array is EMPTY")
                print("   This means explanations are not being generated")
        else:
            print("\n❌ ERROR: 'explanations' field NOT FOUND in response")
            print(f"   Response keys: {list(result.keys())}")
            
    else:
        print(f"\n❌ ERROR: API returned status {response.status_code}")
        print(f"   Response: {response.text}")
        
except requests.exceptions.Timeout:
    print("\n❌ ERROR: Request timed out (took longer than 120 seconds)")
    print("   The API might be processing but taking too long")
    
except requests.exceptions.ConnectionError:
    print("\n❌ ERROR: Could not connect to API")
    print("   Make sure the server is running: python api_server.py")
    
except Exception as e:
    print(f"\n❌ ERROR: {type(e).__name__}: {str(e)}")

print("\n" + "="*60)
print("Test complete!")
print("="*60)
