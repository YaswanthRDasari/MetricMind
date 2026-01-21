import os
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    PROJECT_NAME: str = "MetricMind"
    API_V1_STR: str = "/api/v1"
    
    # LLM
    OPENAI_API_KEY: str = Field(..., env="OPENAI_API_KEY")
    
    # App Metadata DB (SQLite)
    DATABASE_URL: str = Field("sqlite:///./metricmind.db", env="DATABASE_URL")
    
    # Analytics DB (Read-Only Target)
    TARGET_DATABASE_URL: str = Field(..., env="TARGET_DATABASE_URL")
    
    # Security/Policy Defaults
    DEFAULT_MAX_LIMIT: int = 1000
    DEFAULT_TIMEOUT: int = 30 # seconds

    class Config:
        env_file = ".env"

settings = Settings()
