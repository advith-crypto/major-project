import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from statsmodels.tsa.statespace.sarimax import SARIMAX
import warnings
warnings.filterwarnings('ignore')

import weather_service

# File paths
CROP_DATA_FILE = r'c:\Users\Satti\Desktop\anti gravity\project\Crop_recommendation_updated.csv'
PRICE_DATA_FILE = r'c:\Users\Satti\Desktop\anti gravity\project\telangana_crop_prices_5years.csv'

# Crop name mapping
CROP_NAME_MAPPING = {
    'rice': 'Paddy',
    'maize': 'Maize',
    'cotton': 'Cotton',
    'redgram': 'Red Gram',
    'red gram': 'Red Gram',
    'groundnut': 'Groundnut'
}

def get_top_4_crops():
    """Get top 4 crop recommendations from ML model."""
    df = pd.read_csv(CROP_DATA_FILE)
    
    le_soil = LabelEncoder()
    df['soil_type'] = le_soil.fit_transform(df['soil_type'])
    
    le_season = LabelEncoder()
    df['season'] = le_season.fit_transform(df['season'])
    
    le_label = LabelEncoder()
    df['label'] = le_label.fit_transform(df['label'])
    
    X = df[['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall', 'soil_type', 'season', 'water_level_index']]
    y = df['label']
    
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
    
    soil_map = {s.lower(): s for s in le_soil.classes_}
    season_map = {s.lower(): s for s in le_season.classes_}
    
    soil_encoded = le_soil.transform([soil_map[sample_data['soil_type'].lower()]])[0]
    season_encoded = le_season.transform([season_map[sample_data['season'].lower()]])[0]
    
    user_input = np.array([[
        sample_data['N'], sample_data['P'], sample_data['K'],
        sample_data['temperature'], sample_data['humidity'],
        sample_data['ph'], sample_data['rainfall'],
        soil_encoded, season_encoded, sample_data['water_level_index']
    ]])
    
    probs = rf_classifier.predict_proba(user_input)[0]
    top_4_indices = np.argsort(probs)[-4:][::-1]
    top_4_crops = le_label.inverse_transform(top_4_indices)
    
    return list(top_4_crops)

def get_price_coefficient(crop_name):
    """Get average price for a crop."""
    try:
        df = pd.read_csv(PRICE_DATA_FILE)
        df['date'] = pd.to_datetime(df['date'])
        
        mapped_name = CROP_NAME_MAPPING.get(crop_name.lower(), crop_name)
        crop_data = df[df['crop'] == mapped_name].copy()
        
        if crop_data.empty:
            return None
        
        crop_data = crop_data.sort_values('date')
        crop_data.set_index('date', inplace=True)
        monthly_data = crop_data['price_in_inr_per_quintal'].resample('M').mean()
        
        return monthly_data.mean()
    
    except:
        return None

def get_price_coefficients_for_top_4():
    """
    Returns price coefficients for top 4 crops.
    Format: {crop_name: price_coefficient}
    """
    # Get top 4 crops
    top_4_crops = get_top_4_crops()
    
    # Get prices for each crop
    crop_prices = {}
    for crop in top_4_crops:
        price = get_price_coefficient(crop)
        crop_prices[crop] = price
    
    # Filter out crops without price data
    available_prices = {k: v for k, v in crop_prices.items() if v is not None}
    
    if not available_prices:
        return {}
    
    # Normalize to 0-1 scale (price coefficient)
    prices_array = np.array(list(available_prices.values()))
    min_price = prices_array.min()
    max_price = prices_array.max()
    
    price_coefficients = {}
    if max_price > min_price:
        for crop, price in available_prices.items():
            coeff = (price - min_price) / (max_price - min_price)
            price_coefficients[crop] = round(coeff, 3)
    else:
        for crop in available_prices.keys():
            price_coefficients[crop] = 0.5
    
    # Add None for crops without data
    for crop in top_4_crops:
        if crop not in price_coefficients:
            price_coefficients[crop] = None
    
    return price_coefficients

if __name__ == "__main__":
    print("\n" + "="*60)
    print("PRICE COEFFICIENTS FOR TOP 4 CROPS")
    print("="*60)
    
    # Get price coefficients
    coefficients = get_price_coefficients_for_top_4()
    
    # Print results
    print("\nResults:")
    print("-"*60)
    for crop, coeff in coefficients.items():
        if coeff is not None:
            print(f"{crop}: {coeff}")
        else:
            print(f"{crop}: No price data available")
    
    print("\n" + "="*60)
    print("\nNote: Coefficients are normalized (0-1 scale)")
    print("0.000 = Lowest price among top 4")
    print("1.000 = Highest price among top 4")
    print("="*60)
