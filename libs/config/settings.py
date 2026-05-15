from pydantic import Field
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)

class Settings(BaseSettings):
    # Ollama
    ollama_host: str = "http://192.168.0.100:11434"
    ollama_model: str = "phi3:latest"
    ollama_timeout_seconds: int = 300
    ollama_failure_threshold: int = 3
    ollama_cooldown_seconds: int = 60

    # Redis
    redis_host: str = "localhost"
    redis_port: int = 6379

    # PostgreSQL
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "knowledge"
    postgres_user: str = "ai_user"
    postgres_password: str = "ai_password"

    #Gemini
    gemini_api_key: str = ""
    generation_provider: str = "ollama"
    gemini_model: str = "gemini-2.5-flash"

    # Weaviate
    weaviate_host: str = "localhost"
    weaviate_port: int = 8080
    weaviate_grpc_port: int = 50051

    # Application
    log_level: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    use_multi_agent: bool = Field(
    default=False,
    alias="USE_MULTI_AGENT",
    )

# Singleton settings object
settings = Settings()