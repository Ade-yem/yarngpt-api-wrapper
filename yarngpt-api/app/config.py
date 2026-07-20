from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    hf_model_id: str = Field("saheedniyi/YarnGPT2", alias="HF_MODEL_ID")

    # Paths to WavTokenizer weights — required at runtime
    wav_model_path: str = Field(..., alias="WAV_MODEL_PATH")
    wav_config_path: str = Field(..., alias="WAV_CONFIG_PATH")

    # Input guard
    max_text_length: int = Field(1000, alias="MAX_TEXT_LENGTH") # 10000 is the default

    # Generation defaults (clients can override per-request)
    default_temperature: float = Field(0.1, alias="DEFAULT_TEMPERATURE") #1.1
    default_repetition_penalty: float = Field(1.1, alias="DEFAULT_REPETITION_PENALTY") # 1.1
    default_max_length: int = Field(4000, alias="DEFAULT_MAX_LENGTH") # 4000

    # Optional bearer token auth — leave empty to disable
    api_key: str | None = Field(None, alias="API_KEY")

    # How many completed jobs to keep in memory before oldest are evicted
    max_completed_jobs: int = Field(200, alias="MAX_COMPLETED_JOBS") # 200


settings = Settings()
