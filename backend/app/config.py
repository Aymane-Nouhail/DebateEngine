from pydantic import BaseSettings, Field
from functools import lru_cache

class Settings(BaseSettings):
    OPENAI_API_KEY: str = Field(..., description="OpenAI API key")
    DEBUG: bool = False
    ORIGINS: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]

    class Config:
        env_file = ".env"
        case_sensitive = True

@lru_cache()
def get_settings() -> Settings:
    return Settings()
