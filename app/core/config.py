from pathlib import Path
from dotenv import load_dotenv
import os
import re

BASE_DIR = Path(__file__).resolve().parent.parent.parent
ENV_PATH = BASE_DIR / ".env"
load_dotenv(dotenv_path=ENV_PATH)
load_dotenv(override=False)


def normalize_azure_endpoint(value: str) -> str:
    value = (value or "").strip()
    if not value:
        return ""

    if "://" in value:
        match = re.match(r"^(https?://[^/]+)", value)
        if match:
            return match.group(1) + "/"

    return value.rstrip("/") + "/"


def normalize_string(value) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    return str(value).strip()


class Settings:

    def __init__(self):
        self.DATABASE_URL = normalize_string(os.getenv("DATABASE_URL"))

        self.AZURE_OPENAI_API_KEY = normalize_string(
            os.getenv("AZURE_OPENAI_API_KEY")
        )

        self.AZURE_OPENAI_ENDPOINT = normalize_azure_endpoint(
            os.getenv("AZURE_OPENAI_ENDPOINT")
        )

        self.AZURE_OPENAI_API_VERSION = normalize_string(
            os.getenv("AZURE_OPENAI_API_VERSION")
        )

        self.AZURE_OPENAI_DEPLOYMENT = normalize_string(
            os.getenv("AZURE_OPENAI_DEPLOYMENT")
        )

        self.AZURE_SEARCH_ENDPOINT = normalize_string(
            os.getenv("AZURE_SEARCH_ENDPOINT")
        )
        self.AZURE_SEARCH_API_KEY = normalize_string(
            os.getenv("AZURE_SEARCH_API_KEY")
            or os.getenv("AZURE_SEARCH_KEY")
        )
        self.AZURE_SEARCH_INDEX_NAME = normalize_string(
            os.getenv("AZURE_SEARCH_INDEX_NAME")
            or os.getenv("AZURE_SEARCH_INDEX")
            or "dbtalk-index"
        )

        self.AZURE_OPENAI_EMBEDDING_DEPLOYMENT = normalize_string(
            os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT")
        )


settings = Settings()