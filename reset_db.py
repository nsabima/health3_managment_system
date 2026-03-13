import pymysql
import os
from dotenv import load_dotenv

load_dotenv()

DB_USER     = os.environ.get('DB_USER', 'root')
DB_PASSWORD = os.environ.get('DB_PASSWORD', 'Nsabimana@1234')
DB_HOST     = os.environ.get('DB_HOST', 'localhost')
DB_PORT     = int(os.environ.get('DB_PORT', '3306'))
DB_NAME     = os.environ.get('DB_NAME', 'Hospital')

def reset():
    print(f"Connecting to MySQL as {DB_USER}...")
    try:
        conn = pymysql.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            port=DB_PORT
        )
        with conn.cursor() as cursor:
            print(f"Dropping database {DB_NAME}...")
            cursor.execute(f"DROP DATABASE IF EXISTS {DB_NAME}")
            print(f"Creating database {DB_NAME}...")
            cursor.execute(f"CREATE DATABASE {DB_NAME} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        conn.commit()
        conn.close()
        print("Database reset successfully!")
    except Exception as e:
        print(f"Error resetting database: {e}")

if __name__ == "__main__":
    reset()
