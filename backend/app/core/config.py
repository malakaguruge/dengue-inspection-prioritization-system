from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


# Locate the main project root
ROOT_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    APP_ENV: str = "development"
    DATABASE_URL: str
    JWT_SECRET_KEY: str

    model_config = SettingsConfigDict(
        env_file=ROOT_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()

#This configuration loads your environment variables from the root .env, even when you run the backend from the backend directory.