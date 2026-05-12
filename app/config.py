import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+psycopg2://cmsuser:cmspassword@localhost:5432/cmsdb"
    REDIS_URL: str = "redis://localhost:6379/0"
    SECRET_KEY: str = "supersecretkey_change_in_production_please"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    UPLOADS_DIR: str = "/uploads"
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    # Cache TTLs (seconds)
    CACHE_POST_TTL: int = 300        # 5 min for individual posts
    CACHE_LIST_TTL: int = 120        # 2 min for lists

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
