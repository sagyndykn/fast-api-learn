from pydantic import SecretStr, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    jwt_secret_key: SecretStr
    access_token_expire_minutes: int = Field(default=15, gt=0)
    refresh_token_expire_days:int = Field(default=7, gt=0)

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()  # pyright: ignore[reportCallIssue]
