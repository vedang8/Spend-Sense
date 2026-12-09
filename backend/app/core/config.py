from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file = ".env",
        env_file_encoding = "utf-8",
        ignore_extra = True
    )

    DATABASE_URL: str
    ASYNC_DATABASE_URL: str | None = None
    REDIS_URL: str | None = None
    RATE_LIMIT:str = "100/minute"
    SMTP_HOST: str | None = None
    SMTP_PORT: int = 587
    SMTP_USERNAME: str | None = None
    SMTP_PASSWORD: str | None = None
    EMAIL_FROM: str | None = None
    SMTP_USE_TLS: bool = True
    SMTP_TIMEOUT_SECONDS: int = 20

    def get_async_database_url(self) -> str:
        if self.ASYNC_DATABASE_URL:
            return self.ASYNC_DATABASE_URL

        if self.DATABASE_URL.startswith("postgresql+psycopg2://"):
            return self.DATABASE_URL.replace(
                "postgresql+psycopg2://",
                "postgresql+asyncpg://",
                1,
            )

        if self.DATABASE_URL.startswith("postgresql://"):
            return self.DATABASE_URL.replace(
                "postgresql://",
                "postgresql+asyncpg://",
                1,
            )

        if self.DATABASE_URL.startswith("postgresql+asyncpg://"):
            return self.DATABASE_URL

        raise ValueError(
            "DATABASE_URL must use PostgreSQL with psycopg2 or asyncpg."
        )

settings = Settings()