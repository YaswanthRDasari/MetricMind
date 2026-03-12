"""Application configuration loaded from environment variables."""
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    # OpenAI
    openai_api_key: str = Field("", env="OPENAI_API_KEY")

    # JWT
    secret_key: str = Field("change-me", env="SECRET_KEY")
    algorithm: str = Field("HS256", env="ALGORITHM")
    access_token_expire_minutes: int = Field(1440, env="ACCESS_TOKEN_EXPIRE_MINUTES")

    # Databases
    sqlite_url: str = Field("sqlite:///./metricmind.db", env="SQLITE_URL")
    mysql_host: str = Field("localhost", env="MYSQL_HOST")
    mysql_port: int = Field(3306, env="MYSQL_PORT")
    mysql_user: str = Field("root", env="MYSQL_USER")
    mysql_password: str = Field("password", env="MYSQL_PASSWORD")
    mysql_database: str = Field("demo_analytics", env="MYSQL_DATABASE")

    # LLM
    llm_model: str = Field("gpt-4o", env="LLM_MODEL")
    llm_temperature: float = Field(0.0, env="LLM_TEMPERATURE")
    agent_timeout_seconds: int = Field(30, env="AGENT_TIMEOUT_SECONDS")

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
