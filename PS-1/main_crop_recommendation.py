"""
🌾 INTEGRATED CROP RECOMMENDATION SYSTEM 🌾

This is the main entry point that combines all components:
1. Weather Forecasting (seasonal averages)
2. Random Forest ML Model (crop suitability)
3. News Sentiment Analysis (market perception)
4. Price Coefficient Analysis (market value)
5. Final Weighted Scoring (70% RF + 20% Sentiment + 10% Price)

Author: Crop Recommendation System
Date: November 2025
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score
from statsmodels.tsa.statespace.sarimax import SARIMAX
from GoogleNews import GoogleNews
from textblob import TextBlob
import time
import warnings
warnings.filterwarnings('ignore')

# Import explanation generator
from explanation_generator import (
    generate_complete_explanation,
    format_explanation_for_display
)

# ============================================================================
# CONFIGURATION
# ============================================================================

# File paths
CROP_DATA_FILE = r'c:\Users\Satti\Desktop\anti gravity\project\Crop_recommendation_updated.csv'
PRICE_DATA_FILE = r'c:\Users\Satti\Desktop\anti gravity\project\telangana_crop_prices_5years.csv'

# Crop name mapping (ML model names -> Price dataset names)
CROP_NAME_MAPPING = {
    'rice': 'Paddy',
    'maize': 'Maize',
    'cotton': 'Cotton',
    'redgram': 'Red Gram',
    'red gram': 'Red Gram',
    'groundnut': 'Groundnut'
}

# Location (Central India)
LATITUDE = 21.1458
LONGITUDE = 79.0882

# Sample farmer input
FARMER_INPUT = {
    'N': 90,
    'P': 42,
    'K': 43,
    'ph': 6.50,
    'soil_type': 'Clayey',
    'season': 'Kharif',
    'water_level_index': 8.9
}

# ============================================================================
# MODULE 1: WEATHER FORECASTING
# ============================================================================

def get_seasonal_weather_forecast(lat, lon):
    """Get average weather for next 4-6 months growing season."""
    import requests
    from datetime import datetime, timedelta
    
    print("\n" + "="*80)
    print("MODULE 1: SEASONAL WEATHER FORECAST")
    print("="*80)
    
    current_month = datetime.now().month
    season_months = []
    curr = current_month
    for _ in range(6):
        season_months.append(curr)
        curr += 1
        if curr > 12:
            curr = 1
    
    print(f"Planting Month: {datetime(2000, current_month, 1).strftime('%B')}")
    print(f"Growing Season: {season_months}")
    
    # Fetch historical data
    start_year = datetime.now().year - 5
    end_year = datetime.now().year - 1
    
    current_date = datetime.now().date()
    yesterday = current_date - timedelta(days=5)
    
    start_date_str = f"{start_year}-01-01"
    end_date_str = yesterday.strftime("%Y-%m-%d")
    
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": start_date_str,
        "end_date": end_date_str,
        "daily": "temperature_2m_mean,relative_humidity_2m_mean,precipitation_sum",
        "timezone": "auto"
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        daily = data.get("daily", {})
        dates = daily.get("time", [])
        temps = daily.get("temperature_2m_mean", [])
        humidities = daily.get("relative_humidity_2m_mean", [])
        rainfalls = daily.get("precipitation_sum", [])
        
        df = pd.DataFrame({
            "date": pd.to_datetime(dates),
            "temp": temps,
            "humidity": humidities,
            "rainfall": rainfalls
        })
        
        df["Month_Num"] = df["date"].dt.month
        season_data = df[df['Month_Num'].isin(season_months)]
        
        avg_temp = season_data['temp'].mean()
        avg_humidity = season_data['humidity'].mean()
        avg_rainfall = season_data['rainfall'].mean() * 6
        
        print(f"\nSeasonal Forecast (Next 6 months):")
        print(f"  Temperature: {avg_temp:.2f}°C")
        print(f"  Humidity: {avg_humidity:.2f}%")
        print(f"  Total Rainfall: {avg_rainfall:.2f}mm")
        
        return avg_temp, avg_humidity, avg_rainfall
    
    except Exception as e:
        print(f"Weather fetch failed: {e}")
        return 20.87, 82.00, 202.93

# ============================================================================
# MODULE 2: RANDOM FOREST CROP PREDICTION
# ============================================================================

def get_crop_recommendations(farmer_input, weather_data):
    """Train Random Forest and get top 4 crop recommendations."""
    print("\n" + "="*80)
    print("MODULE 2: RANDOM FOREST CROP PREDICTION")
    print("="*80)
    
    # Load dataset
    df = pd.read_csv(CROP_DATA_FILE)
    
    # Encode categorical variables
    le_soil = LabelEncoder()
    df['soil_type'] = le_soil.fit_transform(df['soil_type'])
    
    le_season = LabelEncoder()
    df['season'] = le_season.fit_transform(df['season'])
    
    le_label = LabelEncoder()
    df['label'] = le_label.fit_transform(df['label'])
    
    # Features and Target
    X = df[['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall', 'soil_type', 'season', 'water_level_index']]
    y = df['label']
    
    # Train model
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    rf_classifier = RandomForestClassifier(n_estimators=100, random_state=42)
    rf_classifier.fit(X_train, y_train)
    
    # Evaluate
    y_pred = rf_classifier.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"Model Accuracy: {accuracy * 100:.2f}%")
    
    # Prepare input
    avg_temp, avg_humidity, total_rainfall = weather_data
    
    # Defensive Title Case normalization
    soil_input = farmer_input['soil_type'].strip().title()
    season_input = farmer_input['season'].strip().title()
    
    # Robust soil mapping to handle common aliases
    soil_classes = [s.lower() for s in le_soil.classes_]
    soil_map = {s.lower(): s for s in le_soil.classes_}
    
    # Aliases
    if soil_input.lower() == "black" and "black soil" in soil_classes:
        soil_final = soil_map["black soil"]
    elif soil_input.lower() == "red" and "red soil" in soil_classes:
        soil_final = soil_map["red soil"]
    elif soil_input.lower() in soil_map:
        soil_final = soil_map[soil_input.lower()]
    else:
        # Default to the first class if absolutely no match
        soil_final = le_soil.classes_[0]
        print(f"Warning: Soil type '{soil_input}' not found. Using default: {soil_final}")

    season_map = {s.lower(): s for s in le_season.classes_}
    season_final = season_map.get(season_input.lower(), le_season.classes_[0])
    
    soil_encoded = le_soil.transform([soil_final])[0]
    season_encoded = le_season.transform([season_final])[0]
    
    user_input = np.array([[
        farmer_input['N'], farmer_input['P'], farmer_input['K'],
        avg_temp, avg_humidity,
        farmer_input['ph'], total_rainfall,
        soil_encoded, season_encoded, farmer_input['water_level_index']
    ]])
    
    # Get top 4 predictions
    probs = rf_classifier.predict_proba(user_input)[0]
    top_4_indices = np.argsort(probs)[-4:][::-1]
    top_4_crops = le_label.inverse_transform(top_4_indices)
    top_4_probs = probs[top_4_indices]
    
    rf_scores = {crop: float(prob) for crop, prob in zip(top_4_crops, top_4_probs)}
    
    print("\nTop 4 Recommended Crops:")
    for i, (crop, prob) in enumerate(rf_scores.items(), 1):
        print(f"  {i}. {crop}: {prob:.3f} ({prob*100:.1f}%)")
    
    return rf_scores

# ============================================================================
# MODULE 3: NEWS SENTIMENT ANALYSIS
# ============================================================================

def get_sentiment_analysis(crops):
    """Analyze news sentiment for crops."""
    print("\n" + "="*80)
    print("MODULE 3: NEWS SENTIMENT ANALYSIS")
    print("="*80)
    
    googlenews = GoogleNews(lang='en', period='30d')
    sentiments = {}
    
    for crop in crops:
        print(f"Analyzing {crop}...")
        googlenews.clear()
        googlenews.search(f"{crop} crop market price agriculture news india")
        articles = googlenews.result()
        
        if not articles:
            sentiments[crop] = 0.0
            continue
        
        sentiment_scores = []
        for article in articles[:10]:
            title = article.get('title', '')
            desc = article.get('desc', '')
            text = f"{title} {desc}"
            
            if text.strip():
                blob = TextBlob(text)
                sentiment_scores.append(blob.sentiment.polarity)
        
        if sentiment_scores:
            avg_sentiment = sum(sentiment_scores) / len(sentiment_scores)
            sentiments[crop] = avg_sentiment
        else:
            sentiments[crop] = 0.0
        
        time.sleep(1)
    
    # Normalize to 0-1 scale
    normalized = {}
    for crop, sentiment in sentiments.items():
        normalized[crop] = (sentiment + 1) / 2
        print(f"  {crop}: {normalized[crop]:.3f} (raw: {sentiment:.3f})")
    
    # Return both normalized and raw sentiments
    return normalized, sentiments

# ============================================================================
# MODULE 4: PRICE COEFFICIENT ANALYSIS
# ============================================================================

def get_price_coefficients(crops):
    """Calculate normalized price coefficients."""
    print("\n" + "="*80)
    print("MODULE 4: PRICE COEFFICIENT ANALYSIS")
    print("="*80)
    
    df = pd.read_csv(PRICE_DATA_FILE)
    df['date'] = pd.to_datetime(df['date'])
    
    crop_prices = {}
    for crop in crops:
        mapped_name = CROP_NAME_MAPPING.get(crop.lower(), crop)
        crop_data = df[df['crop'] == mapped_name].copy()
        
        if crop_data.empty:
            crop_prices[crop] = None
            continue
        
        crop_data = crop_data.sort_values('date')
        crop_data.set_index('date', inplace=True)
        monthly_data = crop_data['price_in_inr_per_quintal'].resample('M').mean()
        crop_prices[crop] = monthly_data.mean()
    
    # Normalize
    available_prices = {k: v for k, v in crop_prices.items() if v is not None}
    
    if not available_prices:
        return {crop: 0.5 for crop in crops}
    
    prices_array = np.array(list(available_prices.values()))
    min_price = prices_array.min()
    max_price = prices_array.max()
    
    price_coeffs = {}
    if max_price > min_price:
        for crop, price in available_prices.items():
            price_coeffs[crop] = (price - min_price) / (max_price - min_price)
    else:
        for crop in available_prices.keys():
            price_coeffs[crop] = 0.5
    
    # Add None for missing data
    for crop in crops:
        if crop not in price_coeffs:
            price_coeffs[crop] = None
    
    print("\nPrice Coefficients:")
    for crop, coeff in price_coeffs.items():
        if coeff is not None:
            print(f"  {crop}: {coeff:.3f}")
        else:
            print(f"  {crop}: No data (default 0.5)")
    
    return price_coeffs

# ============================================================================
# MODULE 5: FINAL WEIGHTED SCORING
# ============================================================================

def calculate_final_ranking(rf_scores, sentiment_scores, price_coeffs, raw_sentiments=None, farmer_data=None, weather_data=None):
    """Calculate final weighted scores and rank crops with explanations."""
    print("\n" + "="*80)
    print("MODULE 5: FINAL WEIGHTED SCORING")
    print("="*80)
    print("Formula: 0.8 × RF + 0.1 × Sentiment + 0.1 × Price (Renormalized if price missing)")
    
    final_scores = {}
    
    for crop in rf_scores.keys():
        rf_score = rf_scores.get(crop, 0.0)
        sentiment_score = sentiment_scores.get(crop, 0.5)
        price_coeff = price_coeffs.get(crop)
        
        # New Scoring: 80% ML Model, 10% Sentiment, 10% Price
        # If price is missing (None), we reweight RF to 90% and Sentiment to 10%
        if price_coeff is not None:
            final_score = (0.8 * rf_score) + (0.1 * sentiment_score) + (0.1 * price_coeff)
        else:
            # Renormalize without price data
            price_coeff = 0.5 # For recording only
            final_score = (0.8 * rf_score + 0.1 * sentiment_score) / 0.9
        
        final_scores[crop] = {
            'RF': rf_score,
            'Sentiment': sentiment_score,
            'Price': price_coeff,
            'Final': final_score
        }
    
    # Sort by final score
    sorted_crops = sorted(final_scores.items(), key=lambda x: x[1]['Final'], reverse=True)
    
    print("\n" + "="*80)
    print("FINAL RANKING")
    print("="*80)
    
    # Generate explanations if data is available
    explanations = []
    
    for rank, (crop, scores) in enumerate(sorted_crops, 1):
        final = scores['Final']
        
        if final >= 0.60:
            rating = "🌟🌟🌟🌟🌟 EXCELLENT"
        elif final >= 0.45:
            rating = "⭐⭐⭐⭐ VERY GOOD"
        elif final >= 0.30:
            rating = "⭐⭐⭐ GOOD"
        elif final >= 0.15:
            rating = "⭐⭐ MODERATE"
        else:
            rating = "⭐ LOW"
        
        print(f"\n#{rank}. {crop.upper()}")
        print(f"    Final Score: {final:.3f}")
        print(f"    Rating: {rating}")
        print(f"    Components: RF={scores['RF']:.3f} | Sentiment={scores['Sentiment']:.3f} | Price={scores['Price']:.3f}")
        
        # Generate explanation if we have the necessary data
        if farmer_data and weather_data:
            # Default to 0.0 (Neutral) if raw sentiment is missing
            raw_sentiment = 0.0
            if raw_sentiments:
                raw_sentiment = raw_sentiments.get(crop, 0.0)
            
            explanation = generate_complete_explanation(
                crop, rank, scores, farmer_data, weather_data, raw_sentiment
            )
            explanations.append(explanation)
    
    winner_crop, winner_scores = sorted_crops[0]
    print("\n" + "🏆"*40)
    print(f"🥇 RECOMMENDED CROP: {winner_crop.upper()}")
    print(f"Final Score: {winner_scores['Final']:.3f}/1.000")
    print("🏆"*40)
    
    # Print detailed explanations
    if explanations:
        print("\n" + "="*80)
        print("DETAILED EXPLANATIONS FOR FARMERS")
        print("="*80)
        
        for explanation in explanations:
            formatted = format_explanation_for_display(explanation)
            print(formatted)
    
    return sorted_crops, explanations

# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Main execution flow."""
    print("\n" + "🌾"*40)
    print("INTEGRATED CROP RECOMMENDATION SYSTEM")
    print("🌾"*40)
    
    print(f"\nFarmer Input:")
    print(f"  Location: ({LATITUDE}, {LONGITUDE})")
    print(f"  N-P-K: {FARMER_INPUT['N']}-{FARMER_INPUT['P']}-{FARMER_INPUT['K']}")
    print(f"  pH: {FARMER_INPUT['ph']}")
    print(f"  Soil: {FARMER_INPUT['soil_type']}")
    print(f"  Season: {FARMER_INPUT['season']}")
    
    # Module 1: Weather
    weather_data = get_seasonal_weather_forecast(LATITUDE, LONGITUDE)
    
    # Module 2: Random Forest
    rf_scores = get_crop_recommendations(FARMER_INPUT, weather_data)
    
    # Module 3: Sentiment (returns both normalized and raw)
    crops_list = list(rf_scores.keys())
    sentiment_scores, raw_sentiments = get_sentiment_analysis(crops_list)
    
    # Module 4: Price
    price_coeffs = get_price_coefficients(crops_list)
    
    # Module 5: Final Ranking with Explanations
    final_ranking, explanations = calculate_final_ranking(
        rf_scores, sentiment_scores, price_coeffs,
        raw_sentiments, FARMER_INPUT, weather_data
    )
    
    print("\n" + "="*80)
    print("✅ ANALYSIS COMPLETE")
    print("="*80)

if __name__ == "__main__":
    main()
