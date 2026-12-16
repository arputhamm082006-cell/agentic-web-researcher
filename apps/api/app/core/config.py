"""Configuration settings for the Agentic Web Researcher Platform.

This module defines all configuration settings using Pydantic Settings,
which validates environment variables and provides sensible defaults.
"""

from __future__ import annotations

import logging
from functools import lru_cache
from typing import Any

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def _get_env_or_default(
    env_key: str, default: str | None = None, required: bool = False
) -> str | None:
    """Get environment variable value with optional default and validation."""
    import os

    value = os.environ.get(env_key, default)
    if required and not value:
        raise ValueError(f"Required environment variable {env_key} is not set")
    return value


class Settings(BaseSettings):
    """Application configuration settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Logging
    LOG_LEVEL: str = "INFO"
    """Log level for the application."""
    LOG_FORMAT: str = "json"
    """Log format (json or human)."""

    # Application
    APP_ENV: str = "development"
    """Application environment (development, staging, production)."""
    DEBUG: bool = False
    """Enable debug mode."""
    SERVICE_NAME: str = "agentic-web-researcher-api"
    """Service name for logging and metrics."""
    SERVICE_VERSION: str = "0.1.0"
    """Service version."""

    # CORS
    CORS_ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:8080,http://localhost:8000,https://*.vercel.app"
    """Comma-separated list of allowed CORS origins."""

    # Database
    DATABASE_URL: str | None = None
    """PostgreSQL database connection URL."""
    DATABASE_POOL_SIZE: int = 10
    """Database connection pool size."""
    DATABASE_MAX_OVERFLOW: int = 20
    """Database connection pool max overflow."""
    DATABASE_ECHO: bool = False
    """Log database queries."""
    DATABASE_POOL_TIMEOUT: int = 30
    """Database connection pool timeout in seconds."""

    # Supabase
    SUPABASE_URL: str | None = None
    """Supabase project URL."""
    SUPABASE_ANON_KEY: str | None = None
    """Supabase anonymous key for client-side operations."""
    SUPABASE_SERVICE_KEY: str | None = None
    """Supabase service role key for server-side operations."""
    SUPABASE_JWT_SECRET: str | None = None
    """Supabase JWT secret for token verification."""

    # OpenAI
    OPENAI_API_KEY: str | None = None
    """OpenAI API key."""
    OPENAI_ORG_ID: str | None = None
    """OpenAI organization ID."""
    OPENAI_MODEL: str = "gpt-4o"
    """OpenAI model to use for chat completions."""
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"
    """OpenAI embedding model to use."""
    OPENAI_MAX_TOKEN_LIMIT: int = 8192
    """Maximum token limit for OpenAI completions."""
    OPENAI_API_BASE: str = "https://api.openai.com/v1"
    """Base URL for OpenAI-compatible APIs."""

    # Generic LLM provider (any OpenAI-compatible or Anthropic API)
    LLM_PROVIDER: str = "openai"
    """Provider type: openai (OpenAI-compatible) or anthropic."""
    LLM_API_BASE: str | None = None
    """Base URL for the LLM API. Defaults per provider."""
    LLM_API_KEY: str | None = None
    """API key for the LLM provider. Falls back to OPENAI_API_KEY."""
    LLM_MODEL: str | None = None
    """Model name. Falls back to OPENAI_MODEL."""
    LLM_SYSTEM_PROMPT: str = (
        "You are a helpful research assistant. Give clear, accurate answers and say when you are unsure."
    )
    """Default system prompt for chat completions."""

    # Tavily
    TAVILY_API_KEY: str | None = None
    """Tavily API key."""
    TAVILY_SEARCH_DEPTH: str = "basic"
    """Tavily search depth (basic or advanced)."""
    TAVILY_MAX_RESULTS: int = 10
    """Maximum number of Tavily search results."""
    TAVILY_INCLUDE_RAW_CONTENT: bool = False
    """Include raw content in Tavily search results."""

    # Rate limiting
    RATE_LIMIT_ENABLED: bool = True
    """Enable rate limiting."""
    RATE_LIMIT_REQUESTS_PER_MINUTE: int = 60
    """Maximum requests per minute per IP."""
    RATE_LIMIT_REQUESTS_PER_HOUR: int = 1000
    """Maximum requests per hour per IP."""

    # Research
    RESEARCH_MAX_QUERIES_PER_TOPIC: int = 10
    """Maximum number of search queries per research topic."""
    RESEARCH_MAX_SOURCES_PER_TOPIC: int = 50
    """Maximum number of sources to collect per research topic."""
    RESEARCH_MAX_TOKEN_LIMIT: int = 65536
    """Maximum token limit for research context."""

    # Security
    SECRET_KEY: str | None = None
    """Secret key for signing tokens and sessions."""
    ALLOWED_HOSTS: str = "localhost,127.0.0.1"
    """Comma-separated list of allowed hosts."""
    HTTPS_ENABLED: bool = False
    """Enable HTTPS redirect."""
    CSRF_ENABLED: bool = True
    """Enable CSRF protection."""

    @model_validator(mode="after")
    def validate_settings(self) -> Settings:
        """Validate settings after initialization."""
        # Validate required settings
        required_settings = [
            ("DATABASE_URL", self.DATABASE_URL),
        ]

        for name, value in required_settings:
            if not value:
                raise ValueError(
                    f"Required setting {name} is not configured. "
                    f"Please set the {name} environment variable."
                )

        # Validate CORS origins
        origins = [o.strip() for o in self.CORS_ALLOWED_ORIGINS.split(",")]
        for origin in origins:
            if origin and not (origin.startswith("http://") or origin.startswith("https://")):
                raise ValueError(
                    f"Invalid CORS origin: {origin}. "
                    f"Origins must start with http:// or https://."
                )

        # Validate database URL
        if self.DATABASE_URL and not self.DATABASE_URL.startswith("postgresql://"):
            raise ValueError(
                f"Invalid DATABASE_URL: {self.DATABASE_URL}. "
                f"Database URL must use the postgresql:// scheme."
            )

        return self

    @field_validator("LOG_LEVEL", mode="before")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate log level."""
        valid_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        if v.upper() not in valid_levels:
            raise ValueError(
                f"Invalid LOG_LEVEL: {v}. "
                f"Valid levels: {', '.join(sorted(valid_levels))}"
            )
        return v.upper()

    @field_validator("APP_ENV", mode="before")
    @classmethod
    def validate_app_env(cls, v: str) -> str:
        """Validate application environment."""
        valid_envs = {"development", "staging", "production", "testing"}
        if v.lower() not in valid_envs:
            raise ValueError(
                f"Invalid APP_ENV: {v}. "
                f"Valid environments: {', '.join(sorted(valid_envs))}"
            )
        return v.lower()

    @field_validator("DEBUG", mode="before")
    @classmethod
    def validate_debug(cls, v: Any) -> bool:
        """Validate debug mode."""
        if isinstance(v, str):
            return v.lower() in ("true", "1", "yes", "on")
        return bool(v)

    @field_validator("HTTPS_ENABLED", mode="before")
    @classmethod
    def validate_https_enabled(cls, v: Any) -> bool:
        """Validate HTTPS enabled."""
        if isinstance(v, str):
            return v.lower() in ("true", "1", "yes", "on")
        return bool(v)

    @field_validator("CSRF_ENABLED", mode="before")
    @classmethod
    def validate_csrf_enabled(cls, v: Any) -> bool:
        """Validate CSRF enabled."""
        if isinstance(v, str):
            return v.lower() in ("true", "1", "yes", "on")
        return bool(v)

    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.APP_ENV == "production"

    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.APP_ENV == "development"

    @property
    def is_staging(self) -> bool:
        """Check if running in staging environment."""
        return self.APP_ENV == "staging"

    @property
    def is_testing(self) -> bool:
        """Check if running in testing environment."""
        return self.APP_ENV == "testing"

    @property
    def cors_origins_list(self) -> list[str]:
        """Get CORS origins as a list."""
        return [o.strip() for o in self.CORS_ALLOWED_ORIGINS.split(",") if o.strip()]

    @property
    def allowed_hosts_list(self) -> list[str]:
        """Get allowed hosts as a list."""
        return [h.strip() for h in self.ALLOWED_HOSTS.split(",") if h.strip()]

    def get_database_url_with_pool(self) -> str:
        """Get database URL with connection pool parameters."""
        if not self.DATABASE_URL:
            raise ValueError("DATABASE_URL is not configured")

        # Add connection pool parameters if not present
        if "?" not in self.DATABASE_URL:
            pool_params = (
                f"?pool_size={self.DATABASE_POOL_SIZE}"
                f"&max_overflow={self.DATABASE_MAX_OVERFLOW}"
                f"&pool_timeout={self.DATABASE_POOL_TIMEOUT}"
            )
            return f"{self.DATABASE_URL}{pool_params}"
        return self.DATABASE_URL

    def get_supabase_url(self) -> str:
        """Get Supabase URL."""
        if not self.SUPABASE_URL:
            raise ValueError("SUPABASE_URL is not configured")
        return self.SUPABASE_URL.rstrip("/")

    def get_openai_api_base(self) -> str:
        """Get OpenAI API base URL."""
        return self.OPENAI_API_BASE or "https://api.openai.com/v1"

    def get_tavily_api_base(self) -> str:
        """Get Tavily API base URL."""
        return "https://api.tavily.com"

    def to_dict(self) -> dict[str, Any]:
        """Convert settings to dictionary (excluding sensitive values)."""
        exclude_sensitive = {
            "OPENAI_API_KEY",
            "TAVILY_API_KEY",
            "SECRET_KEY",
            "SUPABASE_JWT_SECRET",
            "SUPABASE_SERVICE_KEY",
            "SUPABASE_ANON_KEY",
            "DATABASE_URL",
            "CORS_ALLOWED_ORIGINS",
            "ALLOWED_HOSTS",
        }

        return {
            k: v
            for k, v in self.model_dump().items()
            if k not in exclude_sensitive
        }


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


# Convenience function for accessing settings
def get_config() -> Settings:
    """Get configuration settings."""
    return get_settings()


# Configure logging based on settings
def configure_logging() -> None:
    """Configure logging based on settings."""
    settings = get_settings()

    # Set up JSON logging if configured
    if settings.LOG_FORMAT == "json":
        try:
            import pythonjsonlogger.jsonlogger as jsonlogger
        except ImportError:
            logging.warning(
                "pythonjsonlogger not installed, falling back to standard logging"
            )
            jsonlogger = None

        if jsonlogger:
            log_handler = logging.StreamHandler()
            formatter = jsonlogger.JsonFormatter(
                fmt="%(asctime)s %(name)s %(levelname)s %(message)s %(filename)s %(lineno)d"
            )
            log_handler.setFormatter(formatter)

            root_logger = logging.getLogger()
            root_logger.setLevel(getattr(logging, settings.LOG_LEVEL, logging.INFO))
            root_logger.handlers = [log_handler]

    # Configure structlog if available
    try:
        import structlog

        structlog.configure(
            processors=[
                structlog.contextvars.merge_contextvars,
                structlog.stdlib.filter_by_level,
                structlog.stdlib.add_logger_name,
                structlog.stdlib.add_log_level,
                structlog.stdlib.PositionalArgumentsFormatter(),
                structlog.processors.TimeStamper(fmt="iso"),
                structlog.processors.StackInfoRenderer(),
                structlog.processors.format_exc_info,
                structlog.processors.UnicodeDecoder(),
                structlog.processors.CallsiteParameterAdder(
                    parameters=[
                        structlog.processors.CallsiteParameter.AdmissionNumber,
                        structlog.processors.CallsiteParameter.ClassName,
                        structlog.processors.CallsiteParameter.FunctionName,
                        structlog.processors.CallsiteParameter.LineNumber,
                    ]
                ),
                structlog.processors.JSONRenderer() if settings.LOG_FORMAT == "json" else structlog.dev.ConsoleRenderer(colors=True),
            ],
            context_class=dict,
            logger_factory=structlog.stdlib.LoggerFactory(),
            wrapper_class=structlog.stdlib.BoundLogger,
            cache_logger_on_first_use=True,
        )
    except ImportError:
        logging.warning("structlog not installed, using standard logging")


# Initialize logging when module is imported
# Logging setup is handled by the app on startup, not at import time.
# This keeps importing config cheap and avoids eager structlog/pythonjsonlogger work.
