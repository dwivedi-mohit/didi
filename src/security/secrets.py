import os
from typing import Optional

from dotenv import load_dotenv

load_dotenv()


class SecretManager:
    @staticmethod
    def get(key: str, default: str = "") -> str:
        return os.getenv(key, default)

    @staticmethod
    def get_db_key() -> Optional[str]:
        key = os.getenv("DB_ENCRYPTION_KEY")
        return key if key else None
