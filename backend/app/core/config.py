from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file = ".env",
        env_file_encoding = "utf-8",
        ignore_extra = True
    )

    DATABASE_URL: str
    REDIS_URL: str | None = None
    RATE_LIMIT:str = "100/minute"

settings = Settings()