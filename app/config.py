from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    mongodb_url: str
    database_name: str = "taskdb"
    secret_key: str
    access_token_expire_minutes: int = 1440

    class Config:
        env_file = ".env"


settings = Settings()
