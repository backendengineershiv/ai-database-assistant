from dotenv import load_dotenv
import os
import re

load_dotenv()


def normalize_azure_endpoint(value: str) -> str:
    value = (value or "").strip()
    if not value:
        return ""

    if "://" in value:
        match = re.match(r"^(https?://[^/]+)", value)
        if match:
            return match.group(1) + "/"

    return value.rstrip("/") + "/"


class Settings:

    DATABASE_URL = os.getenv("DATABASE_URL")

    AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY", "").strip()

    AZURE_OPENAI_ENDPOINT = normalize_azure_endpoint(os.getenv("AZURE_OPENAI_ENDPOINT"))

    AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "").strip()

    AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT", "").strip()


settings = Settings()