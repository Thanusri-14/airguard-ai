import requests
import pandas as pd

url = "https://air-quality-api.open-meteo.com/v1/air-quality"

params = {
    "latitude": 17.385,
    "longitude": 78.4867,
    "hourly": "us_aqi,pm2_5,pm10",
    "past_days": 30,
    "forecast_days": 0,
    "timezone": "Asia/Kolkata"
}

try:
    print("Downloading Hyderabad historical air quality data...")

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()

    data = response.json()

    df = pd.DataFrame(data["hourly"])

    df = df.rename(columns={
        "time": "reading_time",
        "us_aqi": "aqi",
        "pm2_5": "pm25"
    })

    df["reading_time"] = pd.to_datetime(df["reading_time"])

    df = df.dropna(subset=["reading_time", "pm25"])

    df = df.sort_values("reading_time")

    df.to_csv("hyderabad_history.csv", index=False)

    print("Historical data saved successfully!")
    print("Total records:", len(df))
    print(df.head())

except requests.exceptions.RequestException as error:
    print("API Error:", error)

except (KeyError, ValueError, TypeError) as error:
    print("Data Error:", error)