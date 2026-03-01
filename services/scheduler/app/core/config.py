from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=('.env', '../../.env'), extra='ignore')

    env: str = Field(default='dev', alias='ENV')
    log_level: str = Field(default='INFO', alias='LOG_LEVEL')
    postgres_dsn: str = Field(default='postgresql://postgres:postgres@postgres:5432/voice_agent', alias='POSTGRES_DSN_SYNC')
    redis_url: str = Field(default='redis://redis:6379/0', alias='REDIS_URL')
    dialer_base_url: str = Field(default='http://dialer:8001', alias='DIALER_BASE_URL')
    scheduler_poll_seconds: int = Field(default=15, alias='SCHEDULER_POLL_SECONDS')


settings = Settings()
