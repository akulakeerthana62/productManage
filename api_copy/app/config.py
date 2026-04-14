from pydantic_settings import BaseSettings
from dotenv import load_dotenv
import os

load_dotenv()


class Settings(BaseSettings):
    MONGO_URL: str = "mongodb://localhost:27017"
    DATABASE_NAME: str
    JWT_SECRET: str
    JWT_ALGORITHM: str 
    ACCESS_TOKEN_EXPIRE_MINUTES: int 
    ALLOWED_ORIGINS: list[str] =["http://localhost:5173"]
    DEBUG: bool = True

    class Config:
        env_file = ".env" 

settings = Settings()

