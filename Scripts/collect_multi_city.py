import requests
import psycopg
import pandas as pd
import getpass

# Five Indian cities and their coordinates
cities = {
    "Hyderabad": (17.385, 78.4867),
    "Delhi": (28.6139, 77.2090),
    "Mumbai": (19.0760, 72.8777),
    "Bengaluru": (12.9716, 77.5946),
    "Chennai": (13.0827, 80.2707)
}

# Open-Meteo API
url = "https://air-quality-api.open-meteo.com/v1/air-quality"

# Ask for PostgreSQL password
password = getpass.getpass("Enter PostgreSQL password: ")

try:
    # Connect to PostgreSQL
    with psycopg.connect(
        host="localhost",
        port=5433,
        dbname="airguard_db",
        user="postgres",
        password=password
    ) as connection:

        with connection.cursor() as cursor:

            # Create table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS air_quality (
                    id SERIAL PRIMARY KEY,
                    city VARCHAR(100) NOT NULL,
                    reading_time TIMESTAMP NOT NULL,
                    aqi INTEGER,
                    pm25 DOUBLE PRECISION,
                    pm10 DOUBLE PRECISION,
                    UNIQUE(city, reading_time)
                )
            """)

            # Collect data for each city
            for city, (latitude, longitude) in cities.items():

                print(f"\nCollecting data for {city}...")

                params = {
                    "latitude": latitude,
                    "longitude": longitude,
                    "hourly": "us_aqi,pm2_5,pm10",
                    "past_days": 30,
                    "forecast_days": 0,
                    "timezone": "Asia/Kolkata"
                }

                try:
                    response = requests.get(
                        url,
                        params=params,
                        timeout=30
                    )

                    response.raise_for_status()

                    data = response.json()

                    df = pd.DataFrame(data["hourly"])

                    df = df.rename(columns={
                        "time": "reading_time",
                        "us_aqi": "aqi",
                        "pm2_5": "pm25"
                    })

                    df = df.dropna(
                        subset=["reading_time", "pm25"]
                    )

                    # Save data to PostgreSQL
                    for _, row in df.iterrows():

                        cursor.execute("""
                            INSERT INTO air_quality
                            (city, reading_time, aqi, pm25, pm10)
                            VALUES (%s, %s, %s, %s, %s)
                            ON CONFLICT (city, reading_time)
                            DO UPDATE SET
                                aqi = EXCLUDED.aqi,
                                pm25 = EXCLUDED.pm25,
                                pm10 = EXCLUDED.pm10
                        """, (
                            city,
                            row["reading_time"],
                            None if pd.isna(row["aqi"]) else int(row["aqi"]),
                            float(row["pm25"]),
                            None if pd.isna(row["pm10"]) else float(row["pm10"])
                        ))

                    connection.commit()

                    print(f"{city} data saved successfully!")
                    print("Records processed:", len(df))

                except requests.exceptions.RequestException as error:
                    connection.rollback()
                    print(f"API Error for {city}:", error)

                except (KeyError, ValueError, TypeError, psycopg.Error) as error:
                    connection.rollback()
                    print(f"Data/Database Error for {city}:", error)

    print("\nMULTI-CITY DATA COLLECTION COMPLETED!")

except psycopg.Error as error:
    print("PostgreSQL Connection Error:", error)