from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DB_URL: str
    REDIS_URL: str
    PROVIDER_URL: str
    WEBHOOK_URL: str = "http://localhost:8000/api/v1/webhooks/provider"

    TEST_DB_URL: str

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
