import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://postgres:postgres@localhost:5432/library_db",
)
SECRET_KEY = os.getenv("SECRET_KEY", "change-me-in-production-use-long-random-string")
SESSION_COOKIE_NAME = "library_session"
