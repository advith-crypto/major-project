"""
Explanation Generator for Crop Recommendations
Provides human-readable explanations for why crops were recommended
"""

def generate_rf_explanation(crop, rf_score, farmer_data, weather_data):
    """
    Generate explanation for Random Forest score.
    
    Args:
        crop: Crop name
        rf_score: RF probability score (0-1)
        farmer_data: Dict with N, P, K, ph, soil_type, season, water_level_index
        weather_data: Tuple (temperature, humidity, rainfall)
    
    Returns:
        String explanation
    """
    temp, humidity, rainfall = weather_data
    
    # Determine suitability level
    if rf_score >= 0.7:
        suitability = "highly suitable"
        confidence = "very confident"
    elif rf_score >= 0.5:
        suitability = "well-suited"
        confidence = "confident"
    elif rf_score >= 0.3:
        suitability = "moderately suitable"
        confidence = "moderately confident"
    else:
        suitability = "less suitable"
        confidence = "less confident"
    
    explanation = f"Our AI model is {confidence} that {crop} is {suitability} for your conditions. "
    
    # Add specific reasons based on conditions
    reasons = []
    
    # Soil nutrients
    npk_total = farmer_data['N'] + farmer_data['P'] + farmer_data['K']
    if npk_total > 150:
        reasons.append(f"your soil has good nutrient levels (N:{farmer_data['N']}, P:{farmer_data['P']}, K:{farmer_data['K']})")
    elif npk_total > 100:
        reasons.append(f"your soil has adequate nutrient levels")
    else:
        reasons.append(f"your soil nutrient levels may need supplementation")
    
    # pH
    ph = farmer_data['ph']
    if 6.0 <= ph <= 7.5:
        reasons.append(f"the soil pH ({ph}) is ideal for most crops")
    elif 5.5 <= ph < 6.0 or 7.5 < ph <= 8.0:
        reasons.append(f"the soil pH ({ph}) is acceptable")
    else:
        reasons.append(f"the soil pH ({ph}) may need adjustment")
    
    # Weather conditions
    if 20 <= temp <= 30:
        reasons.append(f"the forecasted temperature ({temp:.1f}°C) is favorable")
    elif temp > 30:
        reasons.append(f"the temperature ({temp:.1f}°C) is warm, suitable for heat-tolerant crops")
    else:
        reasons.append(f"the temperature ({temp:.1f}°C) is cool")
    
    # Rainfall
    if rainfall > 150:
        reasons.append(f"expected rainfall ({rainfall:.0f}mm) is good for water-intensive crops")
    elif rainfall > 75:
        reasons.append(f"expected rainfall ({rainfall:.0f}mm) is moderate")
    else:
        reasons.append(f"expected rainfall ({rainfall:.0f}mm) is low, irrigation may be needed")
    
    # Water availability
    water_level = farmer_data['water_level_index']
    if water_level >= 8:
        reasons.append("water availability is excellent")
    elif water_level >= 6:
        reasons.append("water availability is good")
    elif water_level >= 4:
        reasons.append("water availability is moderate")
    else:
        reasons.append("water availability is limited")
    
    # Combine reasons
    if reasons:
        explanation += "This is because " + ", ".join(reasons) + "."
    
    return explanation


def generate_sentiment_explanation(crop, sentiment_score, raw_sentiment):
    """
    Generate explanation for sentiment score.
    
    Args:
        crop: Crop name
        sentiment_score: Normalized sentiment (0-1)
        raw_sentiment: Raw sentiment (-1 to +1)
    
    Returns:
        String explanation
    """
    if raw_sentiment > 0.3:
        sentiment_text = "very positive"
        market_outlook = "strong market demand and favorable conditions"
    elif raw_sentiment > 0.1:
        sentiment_text = "positive"
        market_outlook = "good market prospects"
    elif raw_sentiment > -0.1:
        sentiment_text = "neutral"
        market_outlook = "stable market conditions"
    elif raw_sentiment > -0.3:
        sentiment_text = "slightly negative"
        market_outlook = "some market challenges"
    else:
        sentiment_text = "negative"
        market_outlook = "difficult market conditions"
    
    explanation = (
        f"Recent news and market analysis for {crop} shows {sentiment_text} sentiment. "
        f"This indicates {market_outlook}. "
    )
    
    # Add advice based on sentiment
    if raw_sentiment > 0.2:
        explanation += "This is a good time to consider growing this crop."
    elif raw_sentiment > 0:
        explanation += "Market conditions are favorable for this crop."
    elif raw_sentiment > -0.2:
        explanation += "Market conditions are stable but monitor trends closely."
    else:
        explanation += "Consider market risks carefully before choosing this crop."
    
    return explanation


def generate_price_explanation(crop, price_coeff):
    """
    Generate explanation for price coefficient.
    
    Args:
        crop: Crop name
        price_coeff: Price coefficient (0-1) or None
    
    Returns:
        String explanation
    """
    if price_coeff is None:
        return f"Historical price data for {crop} is limited, so we used average market conditions in our analysis."
    
    if price_coeff >= 0.7:
        trend = "strong upward"
        profitability = "excellent profit potential"
        advice = "This crop shows strong profitability trends."
    elif price_coeff >= 0.55:
        trend = "positive"
        profitability = "good profit potential"
        advice = "This crop has shown favorable pricing trends."
    elif price_coeff >= 0.45:
        trend = "stable"
        profitability = "moderate profit potential"
        advice = "Prices have been relatively stable."
    elif price_coeff >= 0.3:
        trend = "slightly declining"
        profitability = "lower profit margins"
        advice = "Price trends have been somewhat weak."
    else:
        trend = "declining"
        profitability = "challenging profit margins"
        advice = "Recent price trends have been unfavorable."
    
    explanation = (
        f"Based on 5-year price history, {crop} shows a {trend} price trend with {profitability}. "
        f"{advice}"
    )
    
    return explanation


def generate_overall_recommendation(crop, rank, final_score, rf_score, sentiment_score, price_coeff):
    """
    Generate overall recommendation summary.
    
    Args:
        crop: Crop name
        rank: Ranking position (1, 2, 3, 4)
        final_score: Final weighted score
        rf_score: RF score
        sentiment_score: Sentiment score
        price_coeff: Price coefficient
    
    Returns:
        String recommendation
    """
    # Determine recommendation strength
    if rank == 1:
        if final_score >= 0.6:
            strength = "**HIGHLY RECOMMENDED**"
            action = "This is our top choice for you."
        else:
            strength = "**RECOMMENDED**"
            action = "This is our best option based on your conditions."
    elif rank == 2:
        strength = "**GOOD ALTERNATIVE**"
        action = "Consider this as a strong second choice."
    elif rank == 3:
        strength = "**VIABLE OPTION**"
        action = "This could work well as a backup crop."
    else:
        strength = "**POSSIBLE CHOICE**"
        action = "Consider this if other options don't fit your needs."
    
    # Identify strongest factor
    scores = {
        'soil and weather conditions': rf_score * 0.7,
        'market sentiment': sentiment_score * 0.2,
        'price trends': (price_coeff if price_coeff else 0.5) * 0.1
    }
    strongest_factor = max(scores, key=scores.get)
    
    recommendation = (
        f"{strength}\n\n"
        f"{action} "
        f"The recommendation is primarily driven by {strongest_factor}, "
        f"with a final confidence score of {final_score:.1%}."
    )
    
    return recommendation


def generate_complete_explanation(crop, rank, scores, farmer_data, weather_data, raw_sentiment):
    """
    Generate complete explanation for a crop recommendation.
    
    Args:
        crop: Crop name
        rank: Ranking position (1-4)
        scores: Dict with 'RF', 'Sentiment', 'Price', 'Final' scores
        farmer_data: Dict with farmer input data
        weather_data: Tuple (temperature, humidity, rainfall)
        raw_sentiment: Raw sentiment score (-1 to +1)
    
    Returns:
        Dict with structured explanation
    """
    rf_score = scores['RF']
    sentiment_score = scores['Sentiment']
    price_coeff = scores['Price']
    final_score = scores['Final']
    
    explanation = {
        'crop': crop,
        'rank': rank,
        'final_score': final_score,
        'overall_recommendation': generate_overall_recommendation(
            crop, rank, final_score, rf_score, sentiment_score, price_coeff
        ),
        'suitability_explanation': generate_rf_explanation(
            crop, rf_score, farmer_data, weather_data
        ),
        'market_sentiment_explanation': generate_sentiment_explanation(
            crop, sentiment_score, raw_sentiment
        ),
        'price_trend_explanation': generate_price_explanation(
            crop, price_coeff
        ),
        'key_factors': {
            'soil_weather_match': f"{rf_score:.1%}",
            'market_sentiment': f"{sentiment_score:.1%}",
            'price_trend': f"{price_coeff:.1%}" if price_coeff else "N/A"
        }
    }
    
    return explanation


def format_explanation_for_display(explanation):
    """
    Format explanation as readable text for console/UI display.
    
    Args:
        explanation: Dict from generate_complete_explanation
    
    Returns:
        Formatted string
    """
    output = f"\n{'='*80}\n"
    output += f"#{explanation['rank']}. {explanation['crop'].upper()}\n"
    output += f"{'='*80}\n\n"
    
    output += f"{explanation['overall_recommendation']}\n\n"
    
    output += f"📊 DETAILED ANALYSIS:\n\n"
    
    output += f"🌱 Soil & Weather Suitability:\n"
    output += f"   {explanation['suitability_explanation']}\n\n"
    
    output += f"📰 Market Sentiment:\n"
    output += f"   {explanation['market_sentiment_explanation']}\n\n"
    
    output += f"💰 Price Trends:\n"
    output += f"   {explanation['price_trend_explanation']}\n\n"
    
    output += f"📈 Score Breakdown:\n"
    output += f"   • Soil/Weather Match: {explanation['key_factors']['soil_weather_match']}\n"
    output += f"   • Market Sentiment: {explanation['key_factors']['market_sentiment']}\n"
    output += f"   • Price Trend: {explanation['key_factors']['price_trend']}\n"
    output += f"   • Final Score: {explanation['final_score']:.1%}\n"
    
    return output
