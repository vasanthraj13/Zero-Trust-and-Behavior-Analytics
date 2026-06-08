from pydantic import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Zero Trust Platform"
    database_url: str = "postgresql://zt:ztpass@db:5432/ztdb"


settings = Settings()
