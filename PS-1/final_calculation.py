"""
Final Crop Recommendation System
Combines: Random Forest (70%) + Sentiment Analysis (20%) + Price Coefficient (10%)
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import warnings
warnings.filterwarnings('ignore')

# Import our modules
import weather_service
from crop_price import get_price_coefficients_for_top_4
from news_sentiment import get_crop_news_sentiment

# File paths
CROP_DATA_FILE = r'c:\Users\Satti\Desktop\anti gravity\project\Crop_recommendation_updated.csv'

def get_random_forest_scores():
    """
    Get Random Forest probability scores for top 4 crops.
    Returns: dict {crop_name: probability_score (0-1)}
    """
    print("\n" + "="*80)
    print("STEP 1: RANDOM FOREST MODEL PREDICTIONS")
    print("="*80)
    
    # Load and prepare data
    df = pd.read_csv(CROP_DATA_FILE)
    
    le_soil = LabelEncoder()
    df['soil_type'] = le_soil.fit_transform(df['soil_type'])
    
    le_season = LabelEncoder()
    df['season'] = le_season.fit_transform(df['season'])
    
    le_label = LabelEncoder()
    df['label'] = le_label.fit_transform(df['label'])
    
    X = df[['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall', 'soil_type', 'season', 'water_level_index']]
    y = df['label']
    
    # Train model
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    rf_classifier = RandomForestClassifier(n_estimators=100, random_state=42)
    rf_classifier.fit(X_train, y_train)
    
    # Get weather forecast
    lat = 21.1458
    lon = 79.0882
    avg_temp, avg_humidity, total_rainfall = weather_service.get_forecast_season_averages(lat, lon)
    
    if avg_temp is None:
        avg_temp, avg_humidity, total_rainfall = 20.87, 82.00, 202.93
    
    # Sample input
    sample_data = {
        'N': 90, 'P': 42, 'K': 43,
        'temperature': avg_temp, 'humidity': avg_humidity,
        'ph': 6.50, 'rainfall': total_rainfall,
        'soil_type': 'Clayey', 'season': 'Kharif', 'water_level_index': 8.9
    }
    
    # Encode inputs
    soil_classes = [s.lower() for s in le_soil.classes_]
    soil_map = {s.lower(): s for s in le_soil.classes_}
    
    soil_input = sample_data['soil_type'].strip().lower()
    if soil_input == "black" and "black soil" in soil_classes:
        soil_final = soil_map["black soil"]
    elif soil_input in soil_map:
        soil_final = soil_map[soil_input]
    else:
        soil_final = le_soil.classes_[0]

    season_map = {s.lower(): s for s in le_season.classes_}
    season_final = season_map.get(sample_data['season'].lower(), le_season.classes_[0])
    
    soil_encoded = le_soil.transform([soil_final])[0]
    season_encoded = le_season.transform([season_final])[0]
    
    user_input = np.array([[
        sample_data['N'], sample_data['P'], sample_data['K'],
        sample_data['temperature'], sample_data['humidity'],
        sample_data['ph'], sample_data['rainfall'],
        soil_encoded, season_encoded, sample_data['water_level_index']
    ]])
    
    # Get predictions
    probs = rf_classifier.predict_proba(user_input)[0]
    top_4_indices = np.argsort(probs)[-4:][::-1]
    top_4_crops = le_label.inverse_transform(top_4_indices)
    top_4_probs = probs[top_4_indices]
    
    # Create dictionary
    rf_scores = {crop: float(prob) for crop, prob in zip(top_4_crops, top_4_probs)}
    
    print("\nRandom Forest Scores (Probability):")
    for crop, score in rf_scores.items():
        print(f"  {crop}: {score:.3f}")
    
    return rf_scores

def get_sentiment_scores(crops):
    """
    Get sentiment scores for crops.
    Returns: dict {crop_name: sentiment_score (normalized 0-1)}
    """
    print("\n" + "="*80)
    print("STEP 2: NEWS SENTIMENT ANALYSIS")
    print("="*80)
    
    # Get raw sentiment scores (-1 to +1)
    raw_sentiments = get_crop_news_sentiment(crops)
    
    # Normalize to 0-1 scale (shift from [-1,1] to [0,1])
    normalized_sentiments = {}
    for crop, sentiment in raw_sentiments.items():
        # Convert from [-1, 1] to [0, 1]
        normalized = (sentiment + 1) / 2
        normalized_sentiments[crop] = normalized
    
    print("\nNormalized Sentiment Scores (0-1):")
    for crop, score in normalized_sentiments.items():
        print(f"  {crop}: {score:.3f}")
    
    return normalized_sentiments

def calculate_final_scores(rf_scores, sentiment_scores, price_coeffs):
    """
    Calculate final weighted scores.
    Formula: 0.7 * RF + 0.2 * Sentiment + 0.1 * Price
    """
    print("\n" + "="*80)
    print("STEP 4: FINAL SCORE CALCULATION")
    print("="*80)
    print("Formula: 0.7 × Random Forest + 0.2 × Sentiment + 0.1 × Price Coefficient")
    
    final_scores = {}
    
    for crop in rf_scores.keys():
        rf_score = rf_scores.get(crop, 0)
        sentiment_score = sentiment_scores.get(crop, 0.5)  # Default to neutral if missing
        price_coeff = price_coeffs.get(crop, 0.5)  # Default to 0.5 if missing
        
        # Handle None values for price coefficient
        if price_coeff is None:
            price_coeff = 0.5
        
        # Calculate weighted score
        final_score = (0.7 * rf_score) + (0.2 * sentiment_score) + (0.1 * price_coeff)
        
        final_scores[crop] = {
            'RF_Score': rf_score,
            'Sentiment_Score': sentiment_score,
            'Price_Coeff': price_coeff,
            'Final_Score': final_score
        }
    
    return final_scores

def print_results(final_scores):
    """
    Print detailed results and final ranking.
    """
    # Sort by final score
    sorted_crops = sorted(final_scores.items(), key=lambda x: x[1]['Final_Score'], reverse=True)
    
    print("\n" + "="*80)
    print("DETAILED BREAKDOWN")
    print("="*80)
    
    # Create DataFrame for better display
    data = []
    for crop, scores in sorted_crops:
        data.append({
            'Crop': crop,
            'RF_Score': scores['RF_Score'],
            'Sentiment': scores['Sentiment_Score'],
            'Price_Coeff': scores['Price_Coeff'],
            'Final_Score': scores['Final_Score']
        })
    
    df = pd.DataFrame(data)
    
    # Round for display
    numeric_cols = ['RF_Score', 'Sentiment', 'Price_Coeff', 'Final_Score']
    df[numeric_cols] = df[numeric_cols].round(3)
    
    print("\n" + df.to_string(index=False))
    
    print("\n" + "="*80)
    print("FINAL RANKING")
    print("="*80)
    
    for rank, (crop, scores) in enumerate(sorted_crops, 1):
        final_score = scores['Final_Score']
        
        # Determine rating
        if final_score >= 0.60:
            rating = "🌟🌟🌟🌟🌟 EXCELLENT"
        elif final_score >= 0.45:
            rating = "⭐⭐⭐⭐ VERY GOOD"
        elif final_score >= 0.30:
            rating = "⭐⭐⭐ GOOD"
        elif final_score >= 0.15:
            rating = "⭐⭐ MODERATE"
        else:
            rating = "⭐ LOW"
        
        print(f"\n#{rank}. {crop.upper()}")
        print(f"    Final Score: {final_score:.3f}")
        print(f"    Rating: {rating}")
        print(f"    Breakdown:")
        print(f"      • Random Forest: {scores['RF_Score']:.3f} (70% weight)")
        print(f"      • Sentiment:     {scores['Sentiment_Score']:.3f} (20% weight)")
        print(f"      • Price Coeff:   {scores['Price_Coeff']:.3f} (10% weight)")
    
    # Winner
    winner_crop, winner_scores = sorted_crops[0]
    print("\n" + "🏆"*40)
    print(f"🥇 BEST CROP TO GROW: {winner_crop.upper()}")
    print(f"Final Score: {winner_scores['Final_Score']:.3f}/1.000")
    print("🏆"*40)

if __name__ == "__main__":
    print("\n" + "🌾"*40)
    print("FINAL CROP RECOMMENDATION SYSTEM")
    print("Weighted Scoring: RF (70%) + Sentiment (20%) + Price (10%)")
    print("🌾"*40)
    
    # Step 1: Get Random Forest scores
    rf_scores = get_random_forest_scores()
    
    # Step 2: Get Sentiment scores
    crops_list = list(rf_scores.keys())
    sentiment_scores = get_sentiment_scores(crops_list)
    
    # Step 3: Get Price coefficients
    print("\n" + "="*80)
    print("STEP 3: PRICE COEFFICIENT ANALYSIS")
    print("="*80)
    price_coeffs = get_price_coefficients_for_top_4()
    
    print("\nPrice Coefficients (0-1):")
    for crop, coeff in price_coeffs.items():
        if coeff is not None:
            print(f"  {crop}: {coeff:.3f}")
        else:
            print(f"  {crop}: No data (using default 0.5)")
    
    # Step 4: Calculate final scores
    final_scores = calculate_final_scores(rf_scores, sentiment_scores, price_coeffs)
    
    # Step 5: Print results
    print_results(final_scores)
    
    print("\n" + "="*80)
    print("ANALYSIS COMPLETE")
    print("="*80)
