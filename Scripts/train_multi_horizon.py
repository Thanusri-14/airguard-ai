import os
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import psycopg

from dotenv import load_dotenv
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "models"
MODEL_DIR.mkdir(exist_ok=True)

HORIZONS = [1, 6, 24]

FEATURES = [
    "hour",
    "day",
    "month",
    "pm25_current",
    "pm25_lag1",
    "pm25_lag2",
    "pm25_lag3"
]

# Connect to PostgreSQL
with psycopg.connect(
    host=os.getenv("DB_HOST", "127.0.0.1"),
    port=int(os.getenv("DB_PORT", "5433")),
    dbname=os.getenv("DB_NAME", "airguard_db"),
    user=os.getenv("DB_USER", "postgres"),
    password=os.getenv("DB_PASSWORD")
) as connection:

    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT city, reading_time, pm25
            FROM air_quality
            WHERE pm25 IS NOT NULL
            ORDER BY city, reading_time
        """)

        rows = cursor.fetchall()

df = pd.DataFrame(
    rows,
    columns=["city", "reading_time", "pm25"]
)

df["reading_time"] = pd.to_datetime(df["reading_time"])

all_results = []
summary = []

for city in df["city"].unique():

    city_df = df[df["city"] == city].copy()

    city_df = city_df.sort_values("reading_time")

    city_df = city_df.set_index("reading_time")

    # Ensure hourly time alignment
    city_df = city_df.asfreq("h")

    # Keep missing hours as NaN
    city_df["pm25_current"] = city_df["pm25"]

    city_df["pm25_lag1"] = city_df["pm25"].shift(1)
    city_df["pm25_lag2"] = city_df["pm25"].shift(2)
    city_df["pm25_lag3"] = city_df["pm25"].shift(3)

    for horizon in HORIZONS:

        data = city_df.copy()

        # Predict the actual future horizon
        data["target_pm25"] = data["pm25"].shift(-horizon)

        data["forecast_time"] = (
            data.index + pd.Timedelta(hours=horizon)
        )

        data["hour"] = data["forecast_time"].dt.hour
        data["day"] = data["forecast_time"].dt.day
        data["month"] = data["forecast_time"].dt.month

        data = data.dropna(
            subset=FEATURES + ["target_pm25"]
        )

        if len(data) < 100:
            print(f"Skipping {city}, {horizon}h: insufficient data")
            continue

        split = int(len(data) * 0.8)

        X_train = data[FEATURES].iloc[:split]
        X_test = data[FEATURES].iloc[split:]

        y_train = data["target_pm25"].iloc[:split]
        y_test = data["target_pm25"].iloc[split:]

        model = RandomForestRegressor(
            n_estimators=150,
            max_depth=12,
            random_state=42,
            n_jobs=-1
        )

        model.fit(X_train, y_train)

        predictions = model.predict(X_test)

        # Persistence baseline
        baseline = data["pm25_current"].iloc[split:].values

        rf_mae = mean_absolute_error(y_test, predictions)
        rf_rmse = np.sqrt(
            mean_squared_error(y_test, predictions)
        )

        baseline_mae = mean_absolute_error(y_test, baseline)

        model_name = f"{city.lower()}_{horizon}h_model.pkl"

        joblib.dump(
            model,
            MODEL_DIR / model_name
        )

        summary.append({
            "city": city,
            "horizon_hours": horizon,
            "random_forest_mae": round(rf_mae, 3),
            "random_forest_rmse": round(rf_rmse, 3),
            "baseline_mae": round(baseline_mae, 3),
            "best_method": (
                "Random Forest"
                if rf_mae < baseline_mae
                else "Persistence Baseline"
            )
        })

        result = pd.DataFrame({
            "city": city,
            "horizon_hours": horizon,
            "forecast_time": data["forecast_time"].iloc[split:].values,
            "actual_pm25": y_test.values,
            "predicted_pm25": predictions,
            "baseline_pm25": baseline
        })

        all_results.append(result)

        print(
            f"{city} | {horizon}h | "
            f"RF MAE: {rf_mae:.2f} | "
            f"Baseline MAE: {baseline_mae:.2f}"
        )

# Save evaluation data
if all_results:

    pd.concat(all_results).to_csv(
        BASE_DIR / "multi_horizon_evaluation.csv",
        index=False
    )

    pd.DataFrame(summary).to_csv(
        BASE_DIR / "model_summary.csv",
        index=False
    )

    print("\nMULTI-HORIZON TRAINING COMPLETED!")

else:
    print("No models trained. Check available data.")