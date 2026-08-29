from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str
    api_key: str
    model: str
    temperature: float
    timeout_seconds: int

    model_config = SettingsConfigDict(
        env_file=".env"
    )


settings = Settings()