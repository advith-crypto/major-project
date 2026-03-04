"""
╔══════════════════════════════════════════════════════════╗
║       AgriSense AI — Pipeline Diagnostic Tool            ║
║  Tests all 5 modules individually and reports status     ║
╚══════════════════════════════════════════════════════════╝
"""

import sys, os, time, traceback
sys.path.append(os.path.dirname(__file__))

# ── Sample farmer input ──────────────────────────────────
FARMER_INPUT = {
    'N': 90, 'P': 42, 'K': 43,
    'ph': 6.5,
    'soil_type': 'Clayey',
    'season': 'Kharif',
    'water_level_index': 8.9,
}
LAT, LON = 17.3850, 78.4867

PASS = "✅ PASS"
FAIL = "❌ FAIL"
WARN = "⚠️  WARN"

def sep(title=""):
    width = 60
    if title:
        pad = (width - len(title) - 2) // 2
        print(f"\n{'─'*pad} {title} {'─'*(width-pad-len(title)-2)}")
    else:
        print("─" * width)

def result(label, value, status=PASS):
    print(f"  {status}  {label:<30} {value}")

results = {}

# ══════════════════════════════════════════════════════════
# MODULE 1: WEATHER FORECASTING
# ══════════════════════════════════════════════════════════
sep("MODULE 1 · Weather Forecasting")
print("  File: weather_service.py")
print("  Source: Open-Meteo Archive API")

t0 = time.time()
try:
    from weather_service import get_forecast_season_averages
    temp, humidity, rainfall = get_forecast_season_averages(LAT, LON)
    elapsed = round(time.time() - t0, 2)

    if temp is None:
        result("Forecast result", "None returned", WARN)
        results['weather'] = False
    else:
        result("Temperature",   f"{temp:.2f} °C")
        result("Humidity",      f"{humidity:.2f} %")
        result("Rainfall",      f"{rainfall:.2f} mm")
        result("Response time", f"{elapsed}s")
        results['weather'] = True
        weather_data = (temp, humidity, rainfall)

except Exception as e:
    print(f"  {FAIL}  Exception: {e}")
    traceback.print_exc()
    results['weather'] = False
    # Use fallback values so later modules still run
    weather_data = (24.5, 78.0, 200.0)
    print(f"  {WARN}  Using fallback weather: temp=24.5°C, hum=78%, rain=200mm")

# ══════════════════════════════════════════════════════════
# MODULE 2: RANDOM FOREST ML
# ══════════════════════════════════════════════════════════
sep("MODULE 2 · Random Forest ML")
print("  File: crop_recommendation_rf.py (inside main_crop_recommendation.py)")
print("  Training data: Crop_recommendation_updated.csv")

t0 = time.time()
try:
    from main_crop_recommendation import get_crop_recommendations
    rf_scores = get_crop_recommendations(FARMER_INPUT, weather_data)
    elapsed = round(time.time() - t0, 2)

    if not rf_scores:
        result("RF output", "Empty dict", WARN)
        results['rf'] = False
    else:
        print(f"\n  Top crops by RF probability:")
        for crop, score in sorted(rf_scores.items(), key=lambda x: -x[1]):
            bar = '█' * int(score * 30)
            print(f"    {crop:<20} {score:.4f}  {bar}")
        result("Crops ranked",   str(len(rf_scores)))
        result("Response time",  f"{elapsed}s")
        results['rf'] = True

except Exception as e:
    print(f"  {FAIL}  Exception: {e}")
    traceback.print_exc()
    results['rf'] = False
    rf_scores = {'rice': 0.6, 'maize': 0.3, 'cotton': 0.07, 'groundnut': 0.03}
    print(f"  {WARN}  Using mock RF scores for downstream tests")

# ══════════════════════════════════════════════════════════
# MODULE 3: NEWS SENTIMENT ANALYSIS
# ══════════════════════════════════════════════════════════
sep("MODULE 3 · News Sentiment Analysis")
print("  File: news_sentiment.py")
print("  Source: Google News (last 30 days) + TextBlob NLP")

crops_list = list(rf_scores.keys())
t0 = time.time()
try:
    from main_crop_recommendation import get_sentiment_analysis
    sentiment_scores, raw_sentiments = get_sentiment_analysis(crops_list)
    elapsed = round(time.time() - t0, 2)

    if not sentiment_scores:
        result("Sentiment output", "Empty dict", WARN)
        results['sentiment'] = False
    else:
        print(f"\n  Sentiment scores (normalized 0–1):")
        for crop, score in sentiment_scores.items():
            label = "Positive" if score > 0.55 else ("Negative" if score < 0.45 else "Neutral")
            print(f"    {crop:<20} {score:.4f}  [{label}]")
        result("Crops analyzed",  str(len(sentiment_scores)))
        result("Response time",   f"{elapsed}s")
        results['sentiment'] = True

except Exception as e:
    print(f"  {FAIL}  Exception: {e}")
    traceback.print_exc()
    results['sentiment'] = False
    sentiment_scores = {c: 0.5 for c in crops_list}
    raw_sentiments = {c: 0.0 for c in crops_list}
    print(f"  {WARN}  Using neutral (0.5) fallback sentiment scores")

# ══════════════════════════════════════════════════════════
# MODULE 4: PRICE COEFFICIENT ANALYSIS
# ══════════════════════════════════════════════════════════
sep("MODULE 4 · Price Coefficient Analysis")
print("  File: crop_price.py")
print("  Source: telangana_crop_prices_5years.csv")

t0 = time.time()
try:
    from main_crop_recommendation import get_price_coefficients
    price_coeffs = get_price_coefficients(crops_list)
    elapsed = round(time.time() - t0, 2)

    print(f"\n  Normalized price coefficients (0 = lowest, 1 = highest):")
    found = 0
    for crop, coeff in price_coeffs.items():
        if coeff is not None:
            bar = '█' * int(coeff * 20)
            print(f"    {crop:<20} {coeff:.4f}  {bar}")
            found += 1
        else:
            print(f"    {crop:<20} N/A  (not in price dataset)")

    if found == 0:
        result("Price data", "No crops matched price CSV", WARN)
        results['price'] = False
    else:
        result("Crops with price data", f"{found}/{len(crops_list)}")
        result("Response time",         f"{elapsed}s")
        results['price'] = True

except Exception as e:
    print(f"  {FAIL}  Exception: {e}")
    traceback.print_exc()
    results['price'] = False
    price_coeffs = {c: None for c in crops_list}
    print(f"  {WARN}  Price coefficients set to None for all crops")

# ══════════════════════════════════════════════════════════
# MODULE 5: FINAL SCORING & EXPLANATION
# ══════════════════════════════════════════════════════════
sep("MODULE 5 · Final Scoring & Explanation")
print("  Files: final_calculation.py, explanation_generator.py")
print("  Formula: 0.70×RF + 0.20×Sentiment + 0.10×Price")

t0 = time.time()
try:
    from main_crop_recommendation import calculate_final_ranking
    final_ranking, explanations = calculate_final_ranking(
        rf_scores, sentiment_scores, price_coeffs,
        raw_sentiments if 'raw_sentiments' in dir() else {c: 0 for c in crops_list},
        FARMER_INPUT, weather_data
    )
    elapsed = round(time.time() - t0, 2)

    print(f"\n  Final Ranking:")
    for i, (crop, scores) in enumerate(final_ranking, 1):
        medal = ['🥇','🥈','🥉','  '][min(i-1, 3)]
        print(f"    {medal} #{i}  {crop:<18}  Score: {scores['Final']:.4f}"
              f"  (RF:{scores['RF']:.3f} Sent:{scores['Sentiment']:.3f} Price:{scores.get('Price') or 0:.3f})")

    if explanations:
        print(f"\n  Explanation preview for #{1} {final_ranking[0][0]}:")
        exp = explanations[0]
        print(f"    Overall: {exp.get('overall_recommendation','N/A')[:100]}...")
    else:
        print(f"\n  {WARN}  No explanations generated")

    result("Explanations generated", str(len(explanations)))
    result("Response time",          f"{elapsed}s")
    results['scoring'] = True

except Exception as e:
    print(f"  {FAIL}  Exception: {e}")
    traceback.print_exc()
    results['scoring'] = False

# ══════════════════════════════════════════════════════════
# SUMMARY
# ══════════════════════════════════════════════════════════
sep("PIPELINE SUMMARY")

module_names = {
    'weather':   'Module 1 · Weather Forecasting',
    'rf':        'Module 2 · Random Forest ML',
    'sentiment': 'Module 3 · News Sentiment',
    'price':     'Module 4 · Price Analysis',
    'scoring':   'Module 5 · Scoring & Explanation',
}

all_pass = True
for key, name in module_names.items():
    status = PASS if results.get(key) else FAIL
    if not results.get(key): all_pass = False
    print(f"  {status}  {name}")

sep()
if all_pass:
    print("  🟢  All modules operational. Pipeline is fully functional!")
else:
    failed = [name for key, name in module_names.items() if not results.get(key)]
    print(f"  🔴  {len(failed)} module(s) need attention:")
    for f in failed:
        print(f"       → {f}")
sep()
print()
