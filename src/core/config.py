import os
from dotenv import load_dotenv
from pydantic import PostgresDsn, RedisDsn
from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv()

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    ANTHROPIC_API_KEY: str
    DATABASE_URL: PostgresDsn
    REDIS_URL: RedisDsn
    SENDGRID_API_KEY: str

    # CRM OAuth2 Credentials
    ZOHO_CLIENT_ID: str | None = None
    ZOHO_CLIENT_SECRET: str | None = None
    ZOHO_REDIRECT_URI: str | None = None

    HUBSPOT_CLIENT_ID: str | None = None
    HUBSPOT_CLIENT_SECRET: str | None = None
    HUBSPOT_REDIRECT_URI: str | None = None

    SALESFORCE_CLIENT_ID: str | None = None
    SALESFORCE_CLIENT_SECRET: str | None = None
    SALESFORCE_REDIRECT_URI: str | None = None
    SALESFORCE_LOGIN_URL: str = "https://login.salesforce.com"

    # Logging configuration
    LOG_LEVEL: str = "INFO"

    # Polling intervals (in seconds)
    CRM_POLLING_INTERVAL: int = 300
    MARKETING_POLLING_INTERVAL: int = 600
    SUPPORT_POLLING_INTERVAL: int = 300

settings = Settings()
