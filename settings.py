import os
from pydantic_settings import SettingsConfigDict, BaseSettings

class Settings(BaseSettings):
    SECRET_KEY:str
    ALGORITHM:str
    ACCESS_TTL_SECONDS:int
    USER_USERNAME:str
    USER_PASSWORD:str
    LEEWAY_SECONDS:int
    model_config = SettingsConfigDict(
        env_file = os.path.join(os.path.dirname(__file__), ".env")
    )

settings = Settings()
