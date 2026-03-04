import requests
import pandas as pd
from datetime import datetime, timedelta

# --- USER INPUT SECTION ---
LATITUDE = 17.3850
LONGITUDE = 78.4867
START_YEAR = 2020
END_YEAR = datetime.now().year
# --------------------------

def get_monthly_weather_open_meteo(lat, lon, start_year, end_year):
    # print(f"--- Fetching Data from Open-Meteo ---")
    # print(f"Location: {lat}, {lon}")
    
    # Ensure end_date is not in the future (Archive API requires past dates)
    # We'll set end_date to yesterday to be safe
    current_date = datetime.now().date()
    yesterday = current_date - timedelta(days=5)
    
    # If the requested end_year is the current year, cap the date at yesterday
    req_end_date = datetime(end_year, 12, 31).date()
    
    if req_end_date >= current_date:
        final_end_date = yesterday
    else:
        final_end_date = req_end_date

    start_date_str = f"{start_year}-01-01"
    end_date_str = final_end_date.strftime("%Y-%m-%d")
    
    # print(f"Period: {start_date_str} to {end_date_str}")

    # Open-Meteo Archive API
    # daily=temperature_2m_mean,relative_humidity_2m_mean,precipitation_sum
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

        # Extract daily data
        daily = data.get("daily", {})
        dates = daily.get("time", [])
        temps = daily.get("temperature_2m_mean", [])
        humidities = daily.get("relative_humidity_2m_mean", [])
        rainfalls = daily.get("precipitation_sum", [])

        # Create DataFrame
        df = pd.DataFrame({
            "date": pd.to_datetime(dates),
            "temp": temps,
            "humidity": humidities,
            "rainfall": rainfalls
        })

        # Aggregate to Monthly
        # We want: Average Temp, Average Humidity, Total Rainfall per month
        df["Year"] = df["date"].dt.year
        df["Month_Num"] = df["date"].dt.month
        
        monthly_df = df.groupby(["Year", "Month_Num"]).agg({
            "temp": "mean",
            "rainfall": "sum",
            "humidity": "mean"
        }).reset_index()

        # Format Month Name
        monthly_df["Month"] = monthly_df["Month_Num"].apply(lambda x: datetime(2000, x, 1).strftime('%B'))

        # Rename and Reorder
        monthly_df = monthly_df.rename(columns={
            "temp": "Avg_Temperature_C",
            "rainfall": "Total_Rainfall_mm",
            "humidity": "Avg_Humidity_Percent"
        })

        final_df = monthly_df[["Year", "Month", "Month_Num", "Avg_Temperature_C", "Total_Rainfall_mm", "Avg_Humidity_Percent"]].round(2)
        
        return final_df

    except Exception as e:
        print(f"Error fetching data: {e}")
        import traceback
        traceback.print_exc()
        return pd.DataFrame()

def get_forecast_season_averages(lat, lon, start_month_index=None):
    """
    Calculates the average weather for the next 4 months (growing season)
    based on historical data from the last 5 years.
    
    start_month_index: 1 for January, 2 for February, etc. 
                       If None, uses the current month.
    """
    if start_month_index is None:
        start_month_index = datetime.now().month
        
    # Define the growing season (e.g., next 4 months)
    # If start is 11 (Nov), months are [11, 12, 1, 2]
    season_months = []
    curr = start_month_index
    for _ in range(6):
        season_months.append(curr)
        curr += 1
        if curr > 12:
            curr = 1
            
    print(f"\n--- Calculating Seasonal Averages ---")
    print(f"Planting Month: {datetime(2000, start_month_index, 1).strftime('%B')}")
    print(f"Season Months: {season_months}")
    
    # Fetch historical data
    start_year = datetime.now().year - 5
    end_year = datetime.now().year - 1 # Don't include partial current year for stability
    
    df = get_monthly_weather_open_meteo(lat, lon, start_year, end_year)
    
    if df.empty:
        return None, None, None

    # Filter for the specific months of the season
    season_data = df[df['Month_Num'].isin(season_months)]
    
    # Calculate averages
    avg_temp = season_data['Avg_Temperature_C'].mean()
    avg_humidity = season_data['Avg_Humidity_Percent'].mean()
    avg_rainfall = season_data['Total_Rainfall_mm'].mean() * 4 # Approx total for 4 months
    
    return avg_temp, avg_humidity, avg_rainfall

if __name__ == "__main__":
    # 1. Get full history
    # df = get_monthly_weather_open_meteo(LATITUDE, LONGITUDE, START_YEAR, END_YEAR)
    # if not df.empty:
    #     print("\n--- Year-by-Year Monthly Climate Records ---")
    #     print(df.to_markdown(index=False))
        
    # 2. Get Seasonal Averages for Prediction
    t, h, r = get_forecast_season_averages(LATITUDE, LONGITUDE)
    
    if t is not None:
        print(f"\nPredicted Seasonal Conditions (Based on History):")
        print(f"Avg Temp: {t:.2f} °C")
        print(f"Avg Humidity: {h:.2f} %")
        print(f"Total Rainfall: {r:.2f} mm")