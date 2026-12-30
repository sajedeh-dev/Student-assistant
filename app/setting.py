"""Read the application settings from environment variables and .env."""

import os
from pathlib import Path

from dotenv import load_dotenv

# این فایل داخل پوشه app است، ولی .env در ریشه پروژه قرار دارد.
BASE_DIR = Path(__file__).resolve().parent.parent

# override=False: متغیر واقعی سیستم (مثلاً روی سرور) به .env اولویت دارد.
load_dotenv(BASE_DIR / ".env", override=False)


def get_required_env(name: str) -> str:
    """Return an environment variable, or fail with a clear message."""
    value = os.environ.get(name)
    if not value:
        raise ValueError(f"{name} is not set. Copy .env.example to .env and fill it in.")
    return value


APP_NAME = os.environ.get("APP_NAME", "Student Assistant")
API_VERSION = os.environ.get("API_VERSION", "1")
DATABASE_URL = get_required_env("DATABASE_URL")
