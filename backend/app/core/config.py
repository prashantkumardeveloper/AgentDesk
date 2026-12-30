"""Centralized configuration for the AgentDesk backend."""

import os
from functools import lru_cache
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Project & Developer Metadata
    project_name: str = "AgentDesk"
    project_tagline: str = "Multi-Agent AI Customer Support Platform"
    project_version: str = "1.0.0"
    developer_name: str = "Prashant Kumar"
    developer_email: str = "developer.prashant.kumar@gmail.com"
    developer_phone: str = "+91 8102985206"
    github_url: str = "https://github.com/prashantkumardeveloper/AgentDesk"

    # Server
    app_env: str = Field(default="development")
    log_level: str = Field(default="INFO")
    backend_port: int = Field(default=8000)
    cors_origins: str = Field(default="http://localhost:3000,http://127.0.0.1:3000")

    # AI / LLM Provider
    llm_provider: str = Field(default="gemini")
    gemini_api_key: str = Field(default="")
    gemini_model: str = Field(default="gemini-2.5-flash")
    gemini_embedding_model: str = Field(default="text-embedding-004")

    # Database
    mongodb_uri: str = Field(default="")
    mongodb_db_name: str = Field(default="agentdesk")

    # Local persistence for Demo Store (disabled on serverless Vercel)
    persist_demo_store: bool = Field(default_factory=lambda: os.environ.get("VERCEL") != "1")

    @property
    def cors_origin_list(self) -> List[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def is_gemini_configured(self) -> bool:
        return (
            self.llm_provider.lower() == "gemini"
            and bool(self.gemini_api_key.strip())
            and not self.gemini_api_key.strip().startswith("your_")
        )

    @property
    def effective_llm_mode(self) -> str:
        return "gemini" if self.is_gemini_configured else "demo"

    @property
    def is_mongodb_configured(self) -> bool:
        return bool(self.mongodb_uri.strip())


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()
