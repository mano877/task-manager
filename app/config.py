from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Database
    database_url: str = "postgresql://taskmanager:yourpassword@localhost:5432/task_manager"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # JWT
    secret_key: str = "your-secret-key-here"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    # Ollama / LangChain
    ollama_base_url: str = "http://your-ollama-server:11434"
    ollama_model: str = "llama3.1:latest"

    # Logging
    log_dir: str = "logs"
    log_level: str = "INFO"

    # App metadata
    app_name: str = "Mr. TaskBot"
    app_version: str = "0.1.0"


settings = Settings()
