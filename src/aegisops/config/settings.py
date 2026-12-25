
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from aegisops.config.data import DataSettings


class Settings(BaseSettings):
    """Central application configuration."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        extra="ignore",
    )

    app_name: str = "AegisOps"
    environment: str = "development"

    data: DataSettings = Field(default_factory=DataSettings)


settings = Settings()
