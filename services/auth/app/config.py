import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    MONGO_URI: str = os.getenv("MONGO_URI", "mongodb://mongo:27017/booking_db")
    JWT_SECRET: str = os.getenv("JWT_SECRET", "super_secret_access_key_change_me_in_prod")
    JWT_REFRESH_SECRET: str = os.getenv("JWT_REFRESH_SECRET", "super_secret_refresh_key_change_me_in_prod")
    COOKIE_SECURE: bool = os.getenv("COOKIE_SECURE", "False").lower() == "true"
    
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

settings = Settings()