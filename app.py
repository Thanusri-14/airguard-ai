import os
from pathlib import Path
from datetime import timedelta

import pandas as pd
import joblib
import psycopg

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException

# Load environment variables
load_dotenv()

# Create FastAPI application
app = FastAPI(
    title="AirGuard AI",
    description="Multi-City Air Quality Forecasting and Health Advisory API",
    version="2.0"
)

# File paths
BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = BASE_DIR / "pm25_forecast_model.pkl"
CSV_PATH = BASE_DIR / "hyderabad_history.csv"

# Load machine learning model
try:
    model = joblib.load(MODEL_PATH)
except Exception as error:
    print("Model loading error:", error)
    model = None


# Database connection
def get_db_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5433")),
        dbname=os.getenv("DB_NAME", "airguard_db"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD")
    )


# Homepage
@app.get("/")
def home():
    return {
        "project": "AirGuard AI",
        "version": "2.0",
        "status": "Running"
    }


# Health check
@app.get("/health")
def health():
    return {
        "status": "healthy" if model is not None else "unhealthy",
        "model_loaded": model is not None
    }


# List available cities
@app.get("/cities")
def get_cities():
    try:
        with get_db_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT DISTINCT city
                    FROM air_quality
                    ORDER BY city
                """)
                rows = cursor.fetchall()

        return {
            "total_cities": len(rows),
            "cities": [row[0] for row in rows]
        }

    except psycopg.Error:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )


# Predict next-hour PM2.5 for Hyderabad
@app.get("/predict")
def predict():
    if model is None:
        raise HTTPException(
            status_code=503,
            detail="Machine learning model unavailable"
        )

    try:
        df = pd.read_csv(CSV_PATH)
        df["reading_time"] = pd.to_datetime(df["reading_time"])

        df = df.dropna(subset=["reading_time", "pm25"])
        df = df.sort_values("reading_time")
        df = df.drop_duplicates(subset=["reading_time"])

        if len(df) < 4:
            raise HTTPException(
                status_code=400,
                detail="At least 4 readings required"
            )

        latest_time = df["reading_time"].iloc[-1]
        forecast_time = latest_time + timedelta(hours=1)

        features = pd.DataFrame([{
            "hour": forecast_time.hour,
            "day": forecast_time.day,
            "month": forecast_time.month,
            "pm25_current": df["pm25"].iloc[-1],
            "pm25_lag1": df["pm25"].iloc[-2],
            "pm25_lag2": df["pm25"].iloc[-3],
            "pm25_lag3": df["pm25"].iloc[-4]
        }])

        prediction = model.predict(features)[0]

        return {
            "city": "Hyderabad",
            "forecast_time": forecast_time.isoformat(),
            "predicted_pm25": round(float(prediction), 2),
            "unit": "µg/m³",
            "model": "Random Forest"
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# AQI-based health advisories
@app.get("/alerts/{city}")
def get_alerts(city: str):
    try:
        with get_db_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT city, reading_time, aqi, pm25, pm10
                    FROM air_quality
                    WHERE LOWER(city) = LOWER(%s)
                      AND aqi IS NOT NULL
                    ORDER BY reading_time DESC
                    LIMIT 1
                """, (city,))

                row = cursor.fetchone()

        if row is None:
            raise HTTPException(
                status_code=404,
                detail="City data not found"
            )

        city_name, reading_time, aqi, pm25, pm10 = row

        if aqi <= 50:
            category = "Good"
            advisory = "Air quality is generally satisfactory."

        elif aqi <= 100:
            category = "Moderate"
            advisory = "Unusually sensitive people may consider reducing prolonged outdoor exertion."

        elif aqi <= 150:
            category = "Unhealthy for Sensitive Groups"
            advisory = "Sensitive groups should consider reducing prolonged outdoor exertion."

        elif aqi <= 200:
            category = "Unhealthy"
            advisory = "Consider limiting prolonged outdoor exertion."

        elif aqi <= 300:
            category = "Very Unhealthy"
            advisory = "Consider avoiding prolonged outdoor exertion."

        else:
            category = "Hazardous"
            advisory = "Avoid strenuous outdoor activity and follow official local guidance."

        return {
            "city": city_name,
            "reading_time": reading_time.isoformat(),
            "aqi": aqi,
            "aqi_scale": "US AQI",
            "category": category,
            "pm25": pm25,
            "pm10": pm10,
            "advisory": advisory
        }

    except HTTPException:
        raise

    except psycopg.Error:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )
    # -----------------------------------------
# Multi-City, Multi-Horizon ML Forecast API
# -----------------------------------------

@app.get("/forecast/{city}")
def forecast_city(city: str, horizon: int = 1):

    # Supported forecasting horizons
    if horizon not in [1, 6, 24]:
        raise HTTPException(
            status_code=400,
            detail="Horizon must be 1, 6 or 24 hours"
        )

    # Normalize city name
    city_name = city.strip().lower()

    # Load correct model
    model_path = (
        Path(__file__).resolve().parent
        / "models"
        / f"{city_name}_{horizon}h_model.pkl"
    )

    if not model_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Forecast model not found for this city"
        )

    try:
        model = joblib.load(model_path)

        # Retrieve latest historical readings
        with get_db_connection() as connection:

            with connection.cursor() as cursor:

                cursor.execute("""
                    SELECT reading_time, pm25
                    FROM air_quality
                    WHERE LOWER(city) = LOWER(%s)
                      AND pm25 IS NOT NULL
                    ORDER BY reading_time DESC
                    LIMIT 4
                """, (city,))

                rows = cursor.fetchall()

        if len(rows) < 4:
            raise HTTPException(
                status_code=400,
                detail="At least 4 readings are required"
            )

        # Latest reading comes first
        latest_time = rows[0][0]

        forecast_time = latest_time + timedelta(hours=horizon)

        # Same features used during training
        features = pd.DataFrame([{
            "hour": forecast_time.hour,
            "day": forecast_time.day,
            "month": forecast_time.month,
            "pm25_current": rows[0][1],
            "pm25_lag1": rows[1][1],
            "pm25_lag2": rows[2][1],
            "pm25_lag3": rows[3][1]
        }])

        prediction = model.predict(features)[0]

        return {
            "city": city.title(),
            "horizon_hours": horizon,
            "latest_reading_time": latest_time.isoformat(),
            "forecast_time": forecast_time.isoformat(),
            "current_pm25": round(float(rows[0][1]), 2),
            "predicted_pm25": round(float(prediction), 2),
            "unit": "µg/m³",
            "model": "Random Forest Regressor"
        }

    except HTTPException:
        raise

    except psycopg.Error:
        raise HTTPException(
            status_code=503,
            detail="Database is unavailable"
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
