from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_env: str = "development"
    database_path: str = "./data/agent_platform.db"
    api_key: SecretStr = SecretStr("")
    openai_api_key: SecretStr = SecretStr("")
    openai_model: str = "gpt-4.1-mini"
    max_agent_steps: int = 8
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
