"""Application configuration settings."""
from functools import lru_cache
from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    app_name: str = Field(default="Agentic V3 Backend")
    debug: bool = Field(default=False)
    database_url: str = Field(default="postgresql+psycopg://user:pass@localhost:5432/agentic_v3")
    vector_store_path: str = Field(default="./storage/vector_store")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()
