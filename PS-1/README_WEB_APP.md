# 🌾 Crop Recommendation System - Web Application

## Quick Start Guide

### Step 1: Install Dependencies
```bash
pip install fastapi uvicorn pandas numpy scikit-learn statsmodels requests GoogleNews textblob
```

### Step 2: Start the Server

**Option A: Double-click the batch file**
```
start_server.bat
```

**Option B: Run manually**
```bash
python api_server.py
```

### Step 3: Open Your Browser
Navigate to: **http://localhost:8000**

---

## What You'll See

1. **Input Form** - Enter your farm details (N, P, K, pH, soil type, etc.)
2. **Click Submit** - Get AI-powered recommendations
3. **Progressive Results** - Watch as each module displays:
   - 📊 Weather Forecast
   - 🤖 ML Predictions (Top 4 crops)
   - 📰 Sentiment Analysis
   - 💰 Price Analysis
   - 🏆 Final Recommendation

---

## Files in This Project

### Backend (Python)
- `api_server.py` - FastAPI web server
- `main_crop_recommendation.py` - Core ML logic
- `weather_service.py` - Weather forecasting
- `crop_price.py` - Price analysis
- `news_sentiment.py` - Sentiment analysis
- `crop_recommendation_rf.py` - Random Forest model
- `final_calculation.py` - Final scoring

### Frontend (HTML/CSS/JS)
- `static/index.html` - Complete web interface

### Data Files
- `Crop_recommendation_updated.csv` - Training data (2,202 records)
- `telangana_crop_prices_5years.csv` - Price data (9,137 records)

### Utilities
- `start_server.bat` - Easy startup script
- `README_WEB_APP.md` - This file

---

## Technology Stack

### Backend
- **FastAPI** - Modern Python web framework
- **Scikit-learn** - Machine Learning (Random Forest)
- **SARIMA** - Time series price forecasting
- **TextBlob** - Sentiment analysis
- **Open-Meteo API** - Weather data

### Frontend
- **HTML5** - Structure
- **CSS3** - Styling (gradients, animations)
- **Vanilla JavaScript** - All interactivity
- **No frameworks!** - Pure web technologies

---

## API Endpoints

### POST /api/recommend
Get crop recommendations

**Request:**
```json
{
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
```

**Response:**
```json
{
  "weather": {...},
  "rf_predictions": {...},
  "sentiment_scores": {...},
  "price_coefficients": {...},
  "final_ranking": [...],
  "winner": "rice",
  "winner_score": 0.508
}
```

### GET /api/health
Health check

### GET /docs
Interactive API documentation (Swagger UI)

---

## Troubleshooting

### Server won't start
- Check if port 8000 is available
- Verify all dependencies are installed
- Make sure Python 3.8+ is installed

### Frontend shows error
- Ensure the server is running
- Check browser console for errors
- Verify `static/index.html` exists

### API returns errors
- Check that CSV files are present
- Verify internet connection (for weather API)
- Look at server console for error details

---

## Features

✅ Beautiful, responsive UI
✅ Progressive result display
✅ Real-time weather forecasting
✅ AI-powered crop predictions
✅ News sentiment analysis
✅ Historical price analysis
✅ Weighted final scoring
✅ Interactive API documentation

---

## Scoring Formula

```
Final Score = (0.7 × Random Forest) + (0.2 × Sentiment) + (0.1 × Price)
```

---

**Made with ❤️ for Indian Farmers**
