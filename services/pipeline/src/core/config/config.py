from pydantic import BaseSettings


class Settings(BaseSettings):
    app_name: str = "pipeline"
    env: str = "dev"
    log_level: str = "info"
    db_url: str = "postgresql://user:pass@localhost:5432/db"

    class Config:
        env_file = ".env"


settings = Settings()