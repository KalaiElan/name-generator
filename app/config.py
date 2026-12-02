from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    llm_provider: Literal["openai", "azure_openai", "anthropic", "google"] = "openai"
    llm_model: str = "gpt-4o-mini"
    llm_api_key: str | None = None
    azure_openai_endpoint: str | None = None
    azure_openai_api_version: str = "2024-10-21"
    azure_openai_deployment: str | None = None
    generation_temperature: float = Field(default=0.8, ge=0, le=2)
    critic_temperature: float = Field(default=0.1, ge=0, le=2)
    request_timeout_seconds: int = Field(default=60, ge=5, le=300)


@lru_cache
def get_settings() -> Settings:
    return Settings()
