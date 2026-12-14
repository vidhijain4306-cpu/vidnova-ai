from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "VIDNOVA AI"
    frontend_url: str = "http://localhost:3000"


settings = Settings()
