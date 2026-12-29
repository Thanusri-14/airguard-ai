import pandas as pd
import psycopg
import getpass

df = pd.read_csv("hyderabad_history.csv")

password = getpass.getpass("PostgreSQL password: ")

try:
    with psycopg.connect(
        host="localhost",
        port=5433,
        dbname="airguard_db",
        user="postgres",
        password=password
    ) as conn:

        with conn.cursor() as cursor:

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
                    "Hyderabad",
                    row["reading_time"],
                    None if pd.isna(row["aqi"]) else int(row["aqi"]),
                    float(row["pm25"]),
                    None if pd.isna(row["pm10"]) else float(row["pm10"])
                ))

        conn.commit()

    print("Historical data uploaded successfully!")

except psycopg.Error as error:
    print("Database Error:", error)