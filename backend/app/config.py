"""
app/config.py
Application settings loaded from environment variables.
No secrets needed for local MVP — all defaults work out of the box.
"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Ollama configuration
    ollama_base_url: str = "http://localhost:11434"
    ollama_default_model: str = "qwen2.5-coder:7b"
    ollama_timeout: int = 120  # seconds before giving up on generation

    # Database
    database_url: str = "sqlite+aiosqlite:///./specforge.db"

    # App
    app_title: str = "SpecForge API"
    app_version: str = "0.1.0"
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    # Generation limits
    max_input_length: int = 10_000   # chars — prevents runaway prompts
    max_tokens: int = 4096           # max tokens per generation

    class Config:
        env_file = ".env"


# Singleton instance used throughout the app
settings = Settings()
