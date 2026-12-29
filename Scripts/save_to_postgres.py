import requests
import psycopg
import getpass

# --------------------------------
# STEP 1: Connect to Open-Meteo API
# --------------------------------

url = "https://air-quality-api.open-meteo.com/v1/air-quality"

params = {
    "latitude": 17.385,
    "longitude": 78.4867,
    "current": "us_aqi,pm2_5,pm10",
    "timezone": "Asia/Kolkata"
}

try:
    print("Fetching Hyderabad air quality data...")

    response = requests.get(
        url,
        params=params,
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    air = data["current"]

    # --------------------------------
    # STEP 2: Display API Data
    # --------------------------------

    print("\nHYDERABAD AIR QUALITY REPORT")
    print("----------------------------")

    print("Time:", air["time"])
    print("AQI:", air["us_aqi"])
    print("PM2.5:", air["pm2_5"])
    print("PM10:", air["pm10"])

    # --------------------------------
    # STEP 3: Connect to PostgreSQL
    # --------------------------------

    print("\nConnecting to PostgreSQL...")

    password = getpass.getpass(
        "Enter PostgreSQL password: "
    )

    connection = psycopg.connect(
        host="localhost",
        port=5433,
        dbname="airguard_db",
        user="postgres",
        password=password
    )

    print("Connected to PostgreSQL successfully!")

    cursor = connection.cursor()

    # --------------------------------
    # STEP 4: Create Table If Needed
    # --------------------------------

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

    # --------------------------------
    # STEP 5: Insert API Data
    # --------------------------------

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
        "Hyderabad",
        air["time"],
        air["us_aqi"],
        air["pm2_5"],
        air["pm10"]
    ))

    connection.commit()

    print("\nDATA SAVED TO POSTGRESQL SUCCESSFULLY!")

    # --------------------------------
    # STEP 6: Display Stored Data
    # --------------------------------

    cursor.execute("""
        SELECT city, reading_time, aqi, pm25, pm10
        FROM air_quality
        ORDER BY reading_time DESC
        LIMIT 5
    """)

    rows = cursor.fetchall()

    print("\nLATEST DATABASE RECORDS")
    print("----------------------------")

    for row in rows:
        print(row)

    # --------------------------------
    # STEP 7: Close Database
    # --------------------------------

    cursor.close()
    connection.close()

    print("\nPostgreSQL connection closed.")

except requests.exceptions.RequestException as error:
    print("API Error:", error)

except psycopg.Error as error:
    print("PostgreSQL Error:", error)

except (KeyError, ValueError, TypeError) as error:
    print("Data Error:", error)
