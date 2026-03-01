from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=('.env', '../../.env'), extra='ignore')

    env: str = Field(default='dev', alias='ENV')
    log_level: str = Field(default='INFO', alias='LOG_LEVEL')

    twilio_account_sid: str = Field(default='', alias='TWILIO_ACCOUNT_SID')
    twilio_auth_token: str = Field(default='', alias='TWILIO_AUTH_TOKEN')
    twilio_phone_number: str = Field(default='', alias='TWILIO_PHONE_NUMBER')
    twilio_webhook_base_url: str = Field(default='', alias='TWILIO_WEBHOOK_BASE_URL')
    twilio_validate_signature: bool = Field(default=True, alias='TWILIO_VALIDATE_SIGNATURE')
    twilio_signature_base_url: str = Field(default='', alias='TWILIO_SIGNATURE_BASE_URL')

    postgres_dsn: str = Field(default='postgresql://postgres:postgres@postgres:5432/voice_agent', alias='POSTGRES_DSN_SYNC')
    orchestrator_base_url: str = Field(default='http://orchestrator:8000', alias='ORCHESTRATOR_BASE_URL')
    dialer_public_base_url: str = Field(default='', alias='DIALER_PUBLIC_BASE_URL')


settings = Settings()
