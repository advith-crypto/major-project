# Explanation System Documentation

## Overview
The explanation system provides **human-readable explanations** to farmers about why specific crops were recommended. This helps build trust and understanding in the AI recommendations.

## What Gets Explained

### 1. **Soil & Weather Suitability** (70% of final score)
- Analyzes how well the crop matches the farmer's soil conditions (N, P, K, pH)
- Evaluates weather compatibility (temperature, humidity, rainfall)
- Considers water availability
- **Example**: "Our AI model is very confident that Rice is highly suitable for your conditions. This is because your soil has good nutrient levels (N:90, P:42, K:43), the soil pH (6.5) is ideal for most crops, the forecasted temperature (25.5°C) is favorable, expected rainfall (180mm) is good for water-intensive crops, water availability is excellent."

### 2. **Market Sentiment** (20% of final score)
- Analyzes recent news articles about the crop
- Determines if market conditions are favorable
- Provides outlook on demand and challenges
- **Example**: "Recent news and market analysis for Rice shows very positive sentiment. This indicates strong market demand and favorable conditions. This is a good time to consider growing this crop."

### 3. **Price Trends** (10% of final score)
- Analyzes 5-year historical price data
- Identifies upward/downward trends
- Estimates profit potential
- **Example**: "Based on 5-year price history, Rice shows a strong upward price trend with excellent profit potential. This crop shows strong profitability trends."

### 4. **Overall Recommendation**
- Combines all factors into a clear recommendation
- Indicates confidence level
- Provides actionable advice
- **Example**: "**HIGHLY RECOMMENDED** - This is our top choice for you. The recommendation is primarily driven by soil and weather conditions, with a final confidence score of 78.0%."

## How to Use

### In Python Code:
```python
from explanation_generator import generate_complete_explanation, format_explanation_for_display

# Generate explanation
explanation = generate_complete_explanation(
    crop='Rice',
    rank=1,
    scores={'RF': 0.85, 'Sentiment': 0.65, 'Price': 0.72, 'Final': 0.78},
    farmer_data={'N': 90, 'P': 42, 'K': 43, 'ph': 6.5, ...},
    weather_data=(25.5, 78.0, 180.0),
    raw_sentiment=0.3
)

# Display formatted explanation
print(format_explanation_for_display(explanation))
```

### In API Response:
The `/api/recommend` endpoint now includes an `explanations` array with detailed explanations for each recommended crop.

```json
{
  "explanations": [
    {
      "crop": "rice",
      "rank": 1,
      "final_score": 0.78,
      "overall_recommendation": "**HIGHLY RECOMMENDED**...",
      "suitability_explanation": "Our AI model is very confident...",
      "market_sentiment_explanation": "Recent news shows...",
      "price_trend_explanation": "Based on 5-year price history...",
      "key_factors": {
        "soil_weather_match": "85.0%",
        "market_sentiment": "65.0%",
        "price_trend": "72.0%"
      }
    }
  ]
}
```

## Benefits for Farmers

1. **Transparency**: Farmers understand the "why" behind recommendations
2. **Trust**: Clear explanations build confidence in AI decisions
3. **Education**: Farmers learn about soil, weather, and market factors
4. **Decision Making**: Better informed choices about which crops to grow
5. **Risk Assessment**: Understand potential challenges before planting

## Example Output

```
================================================================================
#1. RICE
================================================================================

**HIGHLY RECOMMENDED**

This is our top choice for you. The recommendation is primarily driven by 
soil and weather conditions, with a final confidence score of 78.0%.

📊 DETAILED ANALYSIS:

🌱 Soil & Weather Suitability:
   Our AI model is very confident that Rice is highly suitable for your 
   conditions. This is because your soil has good nutrient levels (N:90, P:42, 
   K:43), the soil pH (6.5) is ideal for most crops, the forecasted temperature 
   (25.5°C) is favorable, expected rainfall (180mm) is good for water-intensive 
   crops, water availability is excellent.

📰 Market Sentiment:
   Recent news and market analysis for Rice shows very positive sentiment. 
   This indicates strong market demand and favorable conditions. This is a 
   good time to consider growing this crop.

💰 Price Trends:
   Based on 5-year price history, Rice shows a strong upward price trend with 
   excellent profit potential. This crop shows strong profitability trends.

📈 Score Breakdown:
   • Soil/Weather Match: 85.0%
   • Market Sentiment: 65.0%
   • Price Trend: 72.0%
   • Final Score: 78.0%
```

## Integration Points

The explanation system is integrated into:

1. **`main_crop_recommendation.py`** - Console output with detailed explanations
2. **`api_server.py`** - API responses include explanation data
3. **Frontend (Future)** - Can display explanations in a user-friendly UI

## Customization

You can customize the explanation thresholds and messages in `explanation_generator.py`:

- Suitability levels (highly suitable, well-suited, etc.)
- Sentiment categories (very positive, positive, neutral, etc.)
- Price trend descriptions (strong upward, stable, declining, etc.)
- Recommendation strengths (highly recommended, good alternative, etc.)
