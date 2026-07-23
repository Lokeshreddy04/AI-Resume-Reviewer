from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "AI Resume Reviewer"
    api_base_url: str = "http://127.0.0.1:8000"
    openai_api_key: str | None = None

    class Config:
        env_file = ".env"


settings = Settings()
