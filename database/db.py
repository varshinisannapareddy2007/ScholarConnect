
import os
import psycopg
from dotenv import load_dotenv
from pathlib import Path

# Load .env from the main project folder
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def get_db_connection():
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise ValueError("DATABASE_URL is missing from .env file")

    connection = psycopg.connect(
        database_url,
        sslmode="require"
    )

    return connection
