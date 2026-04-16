from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data" / "processed"


class Settings(BaseSettings):
    app_name: str = "Retail Analytics API"
    app_env: str = "development"
    api_prefix: str = ""
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    data_source_mode: str = "csv"
    data_file: str = str(DATA_DIR / "retail_transactions_clean.csv")
    supabase_db_url: str | None = None

    model_config = SettingsConfigDict(
        env_file=ROOT_DIR / "backend" / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()

