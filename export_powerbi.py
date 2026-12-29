import os
import pandas as pd
import psycopg

from dotenv import load_dotenv

load_dotenv()

try:
    with psycopg.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "5433")),
        dbname=os.getenv("DB_NAME", "airguard_db"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD")
    ) as connection:

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT
                    city,
                    reading_time,
                    aqi,
                    pm25,
                    pm10
                FROM air_quality
                ORDER BY city, reading_time
            """)

            rows = cursor.fetchall()

    df = pd.DataFrame(
        rows,
        columns=[
            "city",
            "reading_time",
            "aqi",
            "pm25",
            "pm10"
        ]
    )

    df.to_csv("powerbi_air_quality.csv", index=False)

    print("POWER BI EXPORT COMPLETED!")
    print("Total records:", len(df))
    print("Total cities:", df["city"].nunique())

except Exception as error:
    print("EXPORT FAILED!")
    print("Error:", error)