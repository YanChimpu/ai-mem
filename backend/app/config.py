"""
Application configuration.

Reads settings from environment variables and .env file.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """All application settings loaded from env vars."""

    # Claude API
    claude_api_key: str = ""
    claude_model: str = "claude-sonnet-4-20250514"

    # WeChat Mini Program
    wx_appid: str = ""
    wx_secret: str = ""

    # Server
    wiki_data_dir: str = "./data/wiki"
    session_data_dir: str = "./data/sessions"
    max_context_messages: int = 30
    max_tool_rounds: int = 5
    request_timeout: int = 55

    # Auth
    jwt_secret: str = "change-me-in-production"
    jwt_expire_hours: int = 168

    model_config = {"env_file": ".env"}


settings = Settings()
