"""Configuration management for Meta Graph API."""

import json
import os
from pathlib import Path
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class MetaSettings(BaseSettings):
    """Meta API settings from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Required Meta credentials
    meta_app_id: str = Field(..., description="Meta App ID")
    meta_app_secret: str = Field(..., description="Meta App Secret")
    meta_access_token: str = Field(..., description="Meta Access Token")

    # Optional settings
    meta_redirect_uri: str = Field(
        default="https://localhost:8000/callback",
        description="OAuth redirect URI",
    )
    log_level: str = Field(default="INFO", description="Logging level")
    data_dir: str = Field(default="./data", description="Data directory")

    @property
    def app_id(self) -> str:
        return self.meta_app_id

    @property
    def app_secret(self) -> str:
        return self.meta_app_secret

    @property
    def access_token(self) -> str:
        return self.meta_access_token


class AccountConfig:
    """Account configuration manager."""

    def __init__(self, data_dir: str = "./data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.config_file = self.data_dir / "accounts.json"

    def load(self) -> dict:
        """Load account configuration."""
        if not self.config_file.exists():
            return {"facebook_page_id": None, "instagram_account_id": None}

        with open(self.config_file, "r", encoding="utf-8") as f:
            return json.load(f)

    def save(self, config: dict) -> None:
        """Save account configuration."""
        with open(self.config_file, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2)

    def update(
        self,
        facebook_page_id: Optional[str] = None,
        instagram_account_id: Optional[str] = None,
        facebook_page_name: Optional[str] = None,
        instagram_username: Optional[str] = None,
    ) -> dict:
        """Update account configuration."""
        config = self.load()

        if facebook_page_id is not None:
            config["facebook_page_id"] = facebook_page_id
        if instagram_account_id is not None:
            config["instagram_account_id"] = instagram_account_id
        if facebook_page_name is not None:
            config["facebook_page_name"] = facebook_page_name
        if instagram_username is not None:
            config["instagram_username"] = instagram_username

        self.save(config)
        return config

    def is_configured(self) -> bool:
        """Check if accounts are configured."""
        config = self.load()
        return bool(config.get("facebook_page_id"))


def get_settings() -> MetaSettings:
    """Get Meta settings from environment."""
    return MetaSettings()


def get_account_config(data_dir: Optional[str] = None) -> AccountConfig:
    """Get account configuration manager."""
    settings = get_settings()
    data_dir = data_dir or settings.data_dir
    return AccountConfig(data_dir)
