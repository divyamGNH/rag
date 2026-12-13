from pathlib import Path
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

# Get all the env variables.
class Settings(BaseSettings) :
    database_url: str | None = None
    
    upload_directory: Path = Path("data/uploads")
    max_upload_size_bytes: int = 25*1024*1024
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

# Prevent reading env everytime cache it.
@lru_cache
def get_settings() -> Settings:
    return Settings()    