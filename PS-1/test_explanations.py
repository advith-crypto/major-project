"""
Test script to demonstrate the explanation system
"""

from explanation_generator import (
    generate_complete_explanation,
    format_explanation_for_display
)

# Sample data for testing
farmer_data = {
    'N': 90,
    'P': 42,
    'K': 43,
    'ph': 6.50,
    'soil_type': 'Clayey',
    'season': 'Kharif',
    'water_level_index': 8.9
}

weather_data = (25.5, 78.0, 180.0)  # temp, humidity, rainfall

# Sample crop scores
scores = {
    'RF': 0.85,
    'Sentiment': 0.65,
    'Price': 0.72,
    'Final': 0.78
}

raw_sentiment = 0.3  # Positive sentiment

# Generate explanation
explanation = generate_complete_explanation(
    crop='Rice',
    rank=1,
    scores=scores,
    farmer_data=farmer_data,
    weather_data=weather_data,
    raw_sentiment=raw_sentiment
)

# Display formatted explanation
print(format_explanation_for_display(explanation))

print("\n" + "="*80)
print("EXPLANATION DATA STRUCTURE:")
print("="*80)
print("\nYou can access individual components:")
print(f"  - Crop: {explanation['crop']}")
print(f"  - Rank: {explanation['rank']}")
print(f"  - Final Score: {explanation['final_score']:.1%}")
print(f"\n  - Overall Recommendation:\n    {explanation['overall_recommendation']}")
print(f"\n  - Suitability Explanation:\n    {explanation['suitability_explanation']}")
print(f"\n  - Market Sentiment:\n    {explanation['market_sentiment_explanation']}")
print(f"\n  - Price Trends:\n    {explanation['price_trend_explanation']}")
print(f"\n  - Key Factors: {explanation['key_factors']}")
