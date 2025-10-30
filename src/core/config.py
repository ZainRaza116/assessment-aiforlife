from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
	model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False)

	# App
	app_env: str = Field(default="dev")
	secret_key: str = Field(default="dev-secret")
	access_token_exp_minutes: int = Field(default=60)

	# Database
	database_url: str = Field(default="postgresql+psycopg://postgres:postgres@localhost:5432/respiratory")

	# Rate limiting (simple in-memory fallback)
	rate_limit_per_minute: int = Field(default=120)

	# OpenTelemetry
	otel_exporter_otlp_endpoint: str | None = None

	# Data retention (days)
	data_retention_days: int = Field(default=365)


settings = Settings()
