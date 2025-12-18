from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_ignore_empty=True, extra="ignore")

    app_env: str = "dev"
    database_url: str

    @property
    def database_url_sync(self) -> str:
        # Alembic удобнее работать через синхронный драйвер psycopg
        return self.database_url.replace("postgresql+asyncpg", "postgresql+psycopg")

settings = Settings()
