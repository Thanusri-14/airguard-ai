import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

try:
    with psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        connect_timeout=5
    ) as conn:

        with conn.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM air_quality")
            count = cursor.fetchone()[0]

            print("DATABASE CONNECTION SUCCESSFUL!")
            print("Total records:", count)

except Exception as error:
    print("DATABASE CONNECTION FAILED!")
    print("Error type:", type(error).__name__)
    print("Error:", str(error).splitlines()[0])
    