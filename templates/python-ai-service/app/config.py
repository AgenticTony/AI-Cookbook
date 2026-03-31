"""Configuration using pydantic-settings."""

from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Anthropic Claude
    anthropic_api_key: str = Field(..., validation_alias="ANTHROPIC_API_KEY")
    default_model: Literal["claude-sonnet-4-6", "claude-haiku-4-5"] = Field(
        default="claude-sonnet-4-6", validation_alias="DEFAULT_MODEL"
    )
    fallback_model: Literal["claude-sonnet-4-6", "claude-haiku-4-5"] = Field(
        default="claude-haiku-4-5", validation_alias="FALLBACK_MODEL"
    )
    max_tokens: int = Field(default=4000, validation_alias="MAX_TOKENS")
    temperature: float = Field(default=0.7, ge=0.0, le=1.0, validation_alias="TEMPERATURE")

    # API
    api_key_header: str = Field(default="X-API-Key", validation_alias="API_KEY_HEADER")
    allowed_api_keys: list[str] = Field(default_factory=list, validation_alias="API_KEYS")
    require_auth: bool = Field(default=False, validation_alias="REQUIRE_AUTH")

    # Rate limiting
    rate_limit_per_minute: int = Field(default=60, ge=1, validation_alias="RATE_LIMIT_PER_MINUTE")

    # Cost controls
    max_cost_per_request_usd: float = Field(
        default=0.50, ge=0.0, validation_alias="MAX_COST_PER_REQUEST_USD"
    )
    max_tokens_per_request: int = Field(
        default=16000, ge=1, validation_alias="MAX_TOKENS_PER_REQUEST"
    )

    # Service
    app_name: str = Field(default="Python AI Service", validation_alias="APP_NAME")
    app_version: str = Field(default="0.1.0", validation_alias="APP_VERSION")
    log_level: str = Field(default="INFO", validation_alias="LOG_LEVEL")
    environment: Literal["development", "staging", "production"] = Field(
        default="development", validation_alias="ENVIRONMENT"
    )

    @field_validator("allowed_api_keys", mode="before")
    @classmethod
    def parse_api_keys(cls, v: str | list[str]) -> list[str]:
        """Parse comma-separated API keys or return list."""
        if isinstance(v, str):
            return [k.strip() for k in v.split(",") if k.strip()]
        return v


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
