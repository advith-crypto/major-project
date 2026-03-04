import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score

def train_and_predict():
    # Load the dataset
    file_path = r'c:\Users\Satti\Desktop\anti gravity\project\Crop_recommendation_updated.csv'
    try:
        df = pd.read_csv(file_path)
    except FileNotFoundError:
        print(f"Error: File not found at {file_path}")
        return

    # Preprocessing
    # Encoding categorical variables
    # We use different encoders for different columns to keep track of mappings
    le_soil = LabelEncoder()
    df['soil_type'] = le_soil.fit_transform(df['soil_type'])
    
    le_season = LabelEncoder()
    df['season'] = le_season.fit_transform(df['season'])
    
    # Keep the label encoder for the target to decode the prediction later
    le_label = LabelEncoder()
    df['label'] = le_label.fit_transform(df['label'])

    # Features and Target
    # The columns in CSV are: N,P,K,temperature,humidity,ph,rainfall,label,soil_type,season,water_level_index
    # We need to ensure the order of features matches what we use for prediction
    # Feature order: N, P, K, temperature, humidity, ph, rainfall, soil_type, season, water_level_index
    X = df[['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall', 'soil_type', 'season', 'water_level_index']]
    y = df['label']

    # Split the data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Train Random Forest Classifier
    rf_classifier = RandomForestClassifier(n_estimators=100, random_state=42)
    rf_classifier.fit(X_train, y_train)

    # Evaluate
    y_pred = rf_classifier.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"Model Accuracy: {accuracy * 100:.2f}%")

    # Define a single sample to test
    # We will fetch Temperature and Humidity from our Weather Service
    import weather_service
    
    # Coordinates for the farm (Example: Central India)
    lat = 21.1458
    lon = 79.0882
    
    print(f"\nFetching seasonal weather forecast (next 4 months) for location ({lat}, {lon})...")
    # We assume planting now (current month)
    avg_temp, avg_humidity, total_rainfall = weather_service.get_forecast_season_averages(lat, lon)
    
    if avg_temp is None:
        print("Using fallback values for weather.")
        avg_temp = 20.87
        avg_humidity = 82.00
        total_rainfall = 202.93

    sample_data = {
        'N': 90, 'P': 42, 'K': 43, 
        'temperature': avg_temp, 
        'humidity': avg_humidity, 
        'ph': 6.50, 
        'rainfall': total_rainfall,
        'soil_type': 'Clayey', 'season': 'Kharif', 'water_level_index': 8.9
    }

    print("\n" + "="*50)
    print("PREDICTION RESULTS (Top 4 Matches)")
    print("="*50)

    print(f"\nInput Data: {sample_data}")
    
    try:
        # Transform categorical data
        if sample_data['soil_type'] not in le_soil.classes_:
            print(f"Error: Soil type '{sample_data['soil_type']}' not found in training data.")
            return
        if sample_data['season'] not in le_season.classes_:
            print(f"Error: Season '{sample_data['season']}' not found in training data.")
            return

        soil_encoded = le_soil.transform([sample_data['soil_type']])[0]
        season_encoded = le_season.transform([sample_data['season']])[0]
        
        input_array = np.array([[
            sample_data['N'], sample_data['P'], sample_data['K'], 
            sample_data['temperature'], sample_data['humidity'], 
            sample_data['ph'], sample_data['rainfall'], 
            soil_encoded, season_encoded, 
            sample_data['water_level_index']
        ]])
        
        # Get probabilities
        probs = rf_classifier.predict_proba(input_array)[0]
        
        # Get top 4 indices
        top_4_indices = np.argsort(probs)[-4:][::-1]
        top_4_crops = le_label.inverse_transform(top_4_indices)
        top_4_probs = probs[top_4_indices]
        
        for i, (crop, prob) in enumerate(zip(top_4_crops, top_4_probs), 1):
            print(f"{i}. {crop}: {prob*100:.2f}%")
            
    except Exception as e:
        print(f"Prediction failed: {e}")
    
    print("\n" + "="*50)
if __name__ == "__main__":
    train_and_predict()



