from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DB_URL: str
    REDIS_URL: str
    PROVIDER_URL: str
    WEBHOOK_URL: str = "http://localhost:8000/api/v1/webhooks/provider"

    TEST_DB_URL: str

    class Config:
        env_file = ".env"


settings = Settings()
