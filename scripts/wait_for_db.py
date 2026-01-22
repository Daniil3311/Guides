"""
Wait for database to be ready
"""
import time
import sys
from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/organizations_db"
)

max_attempts = 30
attempt = 0

while attempt < max_attempts:
    try:
        engine = create_engine(DATABASE_URL)
        with engine.connect() as conn:
            print("Database is ready!")
            sys.exit(0)
    except OperationalError:
        attempt += 1
        print(f"Waiting for database... ({attempt}/{max_attempts})")
        time.sleep(2)

print("Database is not ready after maximum attempts")
sys.exit(1)
