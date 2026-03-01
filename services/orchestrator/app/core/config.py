from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=('.env', '../../.env'), extra='ignore')

    app_name: str = 'voice-debt-collector'
    env: str = Field(default='dev', alias='ENV')
    log_level: str = Field(default='INFO', alias='LOG_LEVEL')

    gemini_api_key: str = Field(default='', alias='GEMINI_API_KEY')

    twilio_account_sid: str = Field(default='', alias='TWILIO_ACCOUNT_SID')
    twilio_auth_token: str = Field(default='', alias='TWILIO_AUTH_TOKEN')
    twilio_phone_number: str = Field(default='', alias='TWILIO_PHONE_NUMBER')
    twilio_webhook_base_url: str = Field(default='', alias='TWILIO_WEBHOOK_BASE_URL')
    twilio_validate_signature: bool = Field(default=True, alias='TWILIO_VALIDATE_SIGNATURE')
    twilio_signature_base_url: str = Field(default='', alias='TWILIO_SIGNATURE_BASE_URL')

    deepgram_api_key: str = Field(default='', alias='DEEPGRAM_API_KEY')
    deepgram_model: str = Field(default='nova-2-phonecall', alias='DEEPGRAM_MODEL')

    elevenlabs_api_key: str = Field(default='', alias='ELEVENLABS_API_KEY')
    elevenlabs_model_id: str = Field(default='', alias='ELEVENLABS_MODEL_ID')
    elevenlabs_default_voice_id: str = Field(default='', alias='ELEVENLABS_DEFAULT_VOICE_ID')

    postgres_dsn: str = Field(
        default='postgresql+asyncpg://postgres:postgres@postgres:5432/voice_agent',
        alias='POSTGRES_DSN',
    )
    redis_url: str = Field(default='redis://redis:6379/0', alias='REDIS_URL')

    max_stream_silence_ms: int = Field(default=3000, alias='MAX_STREAM_SILENCE_MS')
    barge_in_min_tokens: int = Field(default=3, alias='BARGE_IN_MIN_TOKENS')
    tenant_default: str = Field(default='default', alias='TENANT_DEFAULT')
    behavior_repetition_similarity_threshold: float = Field(
        default=0.82,
        alias='BEHAVIOR_REPETITION_SIMILARITY_THRESHOLD',
    )


settings = Settings()
