from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "ChatWidget API"
    APP_VERSION: str = "0.1.0"
    DATABASE_URL: str = "sqlite:///./chatwidget.db"
    GROQ_API_KEY: str = ""
    SECRET_KEY: str = "change-me-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    TRIAL_REQUESTS_LIMIT: int = 50
    TRIAL_DAYS_LIMIT: int = 3

    class Config:
        env_file = ".env"


settings = Settings()
