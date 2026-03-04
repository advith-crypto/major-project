# Crop Recommendation & Price Forecasting System - Summary

## Overview
This system provides comprehensive crop recommendations based on multiple factors including weather forecasting, Random Forest ML predictions, and SARIMA-based price forecasting.

## Components Created

### 1. **crop_recommendation_rf.py**
- **Purpose**: Recommends top 4 crops based on soil, weather, and environmental conditions
- **Model**: Random Forest Classifier (100% accuracy on training data)
- **Features Used**:
  - N, P, K (Nitrogen, Phosphorus, Potassium)
  - Temperature & Humidity (from seasonal forecast)
  - pH, Rainfall, Soil Type, Season, Water Level Index
- **Output**: Top 4 crop recommendations with probability scores

### 2. **weather_service.py**
- **Purpose**: Fetches historical weather data and calculates seasonal forecasts
- **Data Source**: Open-Meteo Archive API
- **Key Functions**:
  - `get_monthly_weather_open_meteo()`: Fetches 5-year historical data
  - `get_forecast_season_averages()`: Calculates average weather for next 4-6 months
- **Output**: Temperature, Humidity, and Rainfall predictions for growing season

### 3. **crop_price.py**
- **Purpose**: Forecasts crop prices for next 6 months
- **Model**: SARIMA (Seasonal AutoRegressive Integrated Moving Average)
- **Data Source**: telangana_crop_prices_5years.csv (daily prices from 2020-2025)
- **Supported Crops**: Paddy, Cotton, Maize, Red Gram, Groundnut
- **Output**: 
  - Monthly price predictions with 95% confidence intervals
  - Visualization graphs saved as PNG files
  - Average forecasted price

### 4. **news_sentiment.py**
- **Purpose**: Analyzes news sentiment for recommended crops
- **Tools**: GoogleNews API + TextBlob sentiment analysis
- **Output**: Sentiment scores (-1 to +1) for each crop based on recent news

## Data Files

### Input Data:
1. **Crop_recommendation_updated.csv** (2,202 records)
   - Columns: N, P, K, temperature, humidity, ph, rainfall, label, soil_type, season, water_level_index
   - 22 different crops

2. **telangana_crop_prices_5years.csv** (9,137 records)
   - Columns: date, state, crop, price_in_inr_per_quintal
   - Daily prices from 2020-01-01 to 2025-11-24
   - 5 crops: Paddy, Cotton, Maize, Red Gram, Groundnut

## Example Workflow

### Step 1: Get Crop Recommendations
```bash
python crop_recommendation_rf.py
```
**Output Example:**
```
Top 4 Recommended Crops:
1. rice: 43.00%
2. watermelon: 10.00%
3. jute: 10.00%
4. maize: 8.00%
```

### Step 2: Get Price Forecast for Top Crop
```bash
python crop_price.py
```
**Output Example (for Paddy):**
```
Forecast Results:
Month              Predicted_Price_INR  Lower_CI_95%  Upper_CI_95%
December 2024      1789.36             1671.87       1906.85
January 2025       1795.42             1677.93       1912.91
...
```

### Step 3: Analyze News Sentiment
```bash
python news_sentiment.py
```
**Output Example:**
```
Rice: 0.15 (Positive)
Maize: -0.05 (Neutral)
```

## Key Features

### Weather Integration
- Uses **historical seasonal patterns** instead of current weather
- Calculates average conditions for the **next 4-6 months** (growing season)
- More accurate for crop planning than single-month data

### Price Forecasting
- SARIMA model captures both **trend and seasonality**
- 95% confidence intervals for risk assessment
- Visual graphs for easy interpretation

### Sentiment Analysis
- Searches last 30 days of agriculture news
- Analyzes top 10 articles per crop
- Provides market sentiment indicator

## Technical Details

### Dependencies
```
pandas
numpy
scikit-learn
requests
matplotlib
statsmodels
GoogleNews
textblob
```

### Model Parameters

**Random Forest:**
- n_estimators: 100
- random_state: 42

**SARIMA:**
- Order: (1, 1, 1)
- Seasonal Order: (1, 1, 0, 12)
- Seasonality: 12 months

## Future Enhancements

1. **Integration**: Combine all modules into single recommendation engine
2. **Web Interface**: Create Flask/FastAPI web app
3. **Database**: Store predictions and track accuracy
4. **More Crops**: Expand price forecasting to all 22 crops
5. **Regional Data**: Add more states beyond Telangana
6. **Real-time Updates**: Automated daily price and weather updates

## Usage Notes

- **Location**: Currently configured for Central India (Lat: 21.1458, Lon: 79.0882)
- **Season**: Automatically detects current month for seasonal forecasting
- **Customization**: Easy to modify crop names, locations, and forecast periods in each file

---
**Created**: November 2025
**Version**: 1.0
