from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # App
    app_name: str = "TechVocab API"
    debug: bool = False

    # Database
    database_url: str = "sqlite+aiosqlite:///./techvocab.db"

    # Auth
    secret_key: str = "change-me-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24  # 1 day

    # Claude API
    anthropic_api_key: str = ""
    claude_model: str = "claude-sonnet-4-6"


settings = Settings()
