"""
FastAPI Backend for Crop Recommendation System
"""

from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Dict, List, Optional
import sys
import os

sys.path.append(os.path.dirname(__file__))

from main_crop_recommendation import (
    get_seasonal_weather_forecast,
    get_crop_recommendations,
    get_sentiment_analysis,
    get_price_coefficients,
    calculate_final_ranking
)
import auth
from market_api import get_live_market_prices, get_districts_for_state

app = FastAPI(title="Crop Recommendation API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")

# ── Auth Pydantic models ──────────────────────────────────
class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str

class SaveHistoryRequest(BaseModel):
    token: str
    inputs: dict
    result: dict

class UpdateProfileRequest(BaseModel):
    token: str
    name: Optional[str] = None
    phone: Optional[str] = None
    farm_name: Optional[str] = None

# ── Recommendation Pydantic models ────────────────────────
class FarmerInput(BaseModel):
    N: float
    P: float
    K: float
    ph: float
    soil_type: str
    season: str
    water_level_index: float
    latitude: float = 21.1458
    longitude: float = 79.0882

class WeatherResponse(BaseModel):
    temperature: float
    humidity: float
    rainfall: float

class CropScore(BaseModel):
    crop: str
    rf_score: float
    sentiment_score: float
    price_coefficient: Optional[float]
    final_score: float

class CropExplanation(BaseModel):
    crop: str
    rank: int
    final_score: float
    overall_recommendation: str
    suitability_explanation: str
    market_sentiment_explanation: str
    price_trend_explanation: str
    key_factors: Dict[str, str]

class RecommendationResponse(BaseModel):
    weather: WeatherResponse
    rf_predictions: Dict[str, float]
    sentiment_scores: Dict[str, float]
    price_coefficients: Dict[str, Optional[float]]
    final_ranking: List[CropScore]
    winner: str
    winner_score: float
    explanations: List[CropExplanation]

@app.get("/")
async def root():
    """Serve the landing page"""
    return FileResponse("static/landing.html")

@app.get("/landing")
async def landing_page():
    """Serve the landing page (named route)"""
    return FileResponse("static/landing.html")

@app.get("/login")
async def login_page():
    """Serve the login/signup page"""
    return FileResponse("static/log_in.html")

@app.get("/dashboard")
async def dashboard_page():
    """Serve the signed-in user dashboard"""
    return FileResponse("static/dashboard.html")

@app.get("/app")
async def app_page():
    """Serve the main crop recommendation app"""
    return FileResponse("static/index.html")

@app.post("/api/recommend", response_model=RecommendationResponse)
async def get_recommendation(input_data: FarmerInput):
    """Main endpoint to get crop recommendations with explanations"""
    try:
        # Weather Forecast
        weather_data = get_seasonal_weather_forecast(
            input_data.latitude,
            input_data.longitude
        )
        
        # Random Forest Predictions
        farmer_data = {
            'N': input_data.N,
            'P': input_data.P,
            'K': input_data.K,
            'ph': input_data.ph,
            'soil_type': input_data.soil_type.strip().title(),   # normalize: "black" → "Black"
            'season': input_data.season.strip().title(),          # normalize: "kharif" → "Kharif"
            'water_level_index': input_data.water_level_index
        }
        
        rf_scores = get_crop_recommendations(farmer_data, weather_data)
        
        # Sentiment Analysis (returns both normalized and raw)
        crops_list = list(rf_scores.keys())
        sentiment_scores, raw_sentiments = get_sentiment_analysis(crops_list)
        
        # Price Coefficients
        price_coeffs = get_price_coefficients(crops_list)
        
        # Final Ranking with Explanations
        final_ranking, explanations = calculate_final_ranking(
            rf_scores, sentiment_scores, price_coeffs,
            raw_sentiments, farmer_data, weather_data
        )
        
        print(f"Generated {len(explanations)} explanations")
        
        # Format response
        ranking_list = []
        for crop, scores in final_ranking:
            ranking_list.append(CropScore(
                crop=crop,
                rf_score=scores['RF'],
                sentiment_score=scores['Sentiment'],
                price_coefficient=scores['Price'],
                final_score=scores['Final']
            ))
        
        # Format explanations
        explanation_list = []
        for exp in explanations:
            explanation_list.append(CropExplanation(
                crop=exp['crop'],
                rank=exp['rank'],
                final_score=exp['final_score'],
                overall_recommendation=exp['overall_recommendation'],
                suitability_explanation=exp['suitability_explanation'],
                market_sentiment_explanation=exp['market_sentiment_explanation'],
                price_trend_explanation=exp['price_trend_explanation'],
                key_factors=exp['key_factors']
            ))
        
        winner_crop, winner_scores = final_ranking[0]
        
        return RecommendationResponse(
            weather=WeatherResponse(
                temperature=weather_data[0],
                humidity=weather_data[1],
                rainfall=weather_data[2]
            ),
            rf_predictions=rf_scores,
            sentiment_scores=sentiment_scores,
            price_coefficients=price_coeffs,
            final_ranking=ranking_list,
            winner=winner_crop,
            winner_score=winner_scores['Final'],
            explanations=explanation_list
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ── Auth Endpoints ────────────────────────────────────────
@app.post("/api/auth/register")
async def register(req: RegisterRequest):
    """Register a new user"""
    try:
        user, token = auth.register_user(req.name, req.email, req.password)
        return {"user": user, "token": token}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DB error: {str(e)}")

@app.post("/api/auth/login")
async def login(req: LoginRequest):
    """Login and receive a token"""
    try:
        user, token = auth.login_user(req.email, req.password)
        return {"user": user, "token": token}
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DB error: {str(e)}")

@app.get("/api/auth/me")
async def get_me(authorization: Optional[str] = Header(None)):
    """Get current user from Bearer token"""
    token = None
    if authorization and authorization.startswith("Bearer "):
        token = authorization[7:]
    user = auth.get_user_by_token(token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid or missing token")
    return {"user": user}

@app.patch("/api/auth/profile")
async def update_profile(req: UpdateProfileRequest):
    """Update user profile fields (name, phone, farm_name)"""
    try:
        user = auth.update_profile(req.token, req.name, req.phone, req.farm_name)
        return {"user": user}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DB error: {str(e)}")

# ── History Endpoints ─────────────────────────────────────
@app.post("/api/history/save")
async def save_history(req: SaveHistoryRequest):
    """Save a recommendation result to history"""
    try:
        entry = auth.save_history(req.token, req.inputs, req.result)
        return {"saved": True, "entry": entry}
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DB error: {str(e)}")

@app.get("/api/history")
async def get_history(authorization: Optional[str] = Header(None)):
    """Get recommendation history for the logged-in user"""
    token = None
    if authorization and authorization.startswith("Bearer "):
        token = authorization[7:]
    try:
        history = auth.get_history(token)
        return {"history": history}
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DB error: {str(e)}")

# ── Market Price Endpoints ────────────────────────────────
@app.get("/api/market/live-prices")
async def get_market_prices(state: str, district: Optional[str] = None, market: Optional[str] = None):
    """Fetch live market prices for a given state/district/market"""
    try:
        records = get_live_market_prices(state, district, market)
        from datetime import datetime
        return {"records": records, "timestamp": str(datetime.now())}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch market prices: {str(e)}")

@app.get("/api/market/districts")
async def get_districts(state: str):
    """Fetch all available districts for a given state"""
    try:
        districts = get_districts_for_state(state)
        return {"districts": districts}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch districts: {str(e)}")

# ── Health Check ──────────────────────────────────────────
@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "Crop Recommendation API is running"}

if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*60)
    print("🌾 Starting Crop Recommendation API Server")
    print("="*60)
    print("API Documentation: http://localhost:8000/docs")
    print("Frontend: http://localhost:8000")
    print("="*60 + "\n")
    
    uvicorn.run(app, host="127.0.0.1", port=8000)
