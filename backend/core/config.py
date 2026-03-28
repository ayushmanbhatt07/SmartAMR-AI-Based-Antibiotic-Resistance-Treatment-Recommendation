import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict
from urllib.parse import quote_plus

load_dotenv()
class Settings(BaseSettings):
    # ✅ Database
    MYSQL_USER: str
    MYSQL_PASSWORD: str
    MYSQL_HOST: str
    MYSQL_PORT: int
    MYSQL_DATABASE: str

    # ✅ JWT Auth (ADD THESE 👇)
    SECRET_KEY: str
    ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int

    model_config = SettingsConfigDict(env_file=".env")
settings = Settings()

# ✅ encode password safely
encoded_password = quote_plus(settings.MYSQL_PASSWORD)

DATABASE_URL = (
    f"mysql+pymysql://{settings.MYSQL_USER}:{encoded_password}"
    f"@{settings.MYSQL_HOST}:{settings.MYSQL_PORT}/{settings.MYSQL_DATABASE}"
)

print("DATABASE_URL:", DATABASE_URL)