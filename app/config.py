from pydantic import SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    database_path: str = "./data/agent_platform.db"
    api_key: SecretStr = SecretStr("")
    openai_api_key: SecretStr = SecretStr("")
    openai_model: str = "gpt-4.1-mini"
    max_agent_steps: int = 8
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @model_validator(mode="after")
    def require_api_key_in_production(self):
        if self.app_env.lower() == "production" and not self.api_key.get_secret_value():
            raise ValueError("API_KEY must be configured when APP_ENV=production")
        return self


settings = Settings()
