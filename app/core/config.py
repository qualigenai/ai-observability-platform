# app/core/config.py
import os
from pathlib import Path
from dotenv import load_dotenv

# Automatically look for a .env file in the root directory
env_path = Path(__file__).resolve().parent.parent.parent / '.env'
load_dotenv(dotenv_path=env_path)


class Settings:
    PROJECT_NAME: str = "QualiGenAI Observability Platform"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"

    # Environment config
    ENV: str = os.getenv("ENV", "development")
    DEBUG: bool = os.getenv("DEBUG", "True").lower() == "true"

    # Storage settings
    DB_FILE: str = os.getenv("DB_FILE", "observability_vault.duckdb")

    # Port configuration
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", 8000))


# Instantiate a singleton instance for import across the app
settings = Settings()