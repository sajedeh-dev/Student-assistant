import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env" , override=True)

def get_env_app_name() -> str:
    return os.environ.get("APP_Name","my app url")


def get_env_api_url() -> str:
    url= os.environ.get("API_VERSION","1")
    if not url:
        raise ValueError("API_VERSION is not set in the environment variables.")
    return url



APP_NAME = get_env_app_name()
API_URL = get_env_api_url()
