from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Veritabanı
    DATABASE_URL: str
    
    # Redis
    REDIS_URL: str
    
    # JWT
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Celery
    CELERY_BROKER_URL: str
    CELERY_RESULT_BACKEND: str
    
    # Admin
    ADMIN_USERNAME: str = "admin"
    ADMIN_EMAIL: str = "admin@cyberguard.com"
    ADMIN_PASSWORD: str = "CyberGuard2024!"
    
    # Ödeme
    IYZICO_API_KEY: Optional[str] = None
    IYZICO_SECRET_KEY: Optional[str] = None
    
    # Environment
    ENV: str = "development"  # development, production
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
