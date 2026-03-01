# app/core/settings.py
# Centralized application configuration using Pydantic Settings.

from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    """
    Centralized application configuration.
    Loaded from environment variables and .env file.
    """

    # ----------------------------
    # OpenAI (Primary LLM)
    # ----------------------------
    OPENAI_API_KEY: Optional[str] = Field(default=None)

    # ----------------------------
    # OpenRouter (Fallback LLM)
    # ----------------------------
    OPENROUTER_API_KEY: Optional[str] = Field(default=None)
    OPENROUTER_MODEL: str = Field(default="nvidia/nemotron-3-nano-30b-a3b:free")

    # ----------------------------
    # ElevenLabs (Voice)
    # ----------------------------
    ELEVENLABS_API_KEY: Optional[str] = Field(default=None)
    ELEVENLABS_VOICE_ID: Optional[str] = Field(default=None)

    # ----------------------------
    # Travel APIs
    # ----------------------------
    # ----------------------------
    # Travel APIs
    # ----------------------------
    # Duffel (Flights)
    DUFFEL_API_TOKEN: Optional[str] = Field(default=None)
    
    # Hotelbeds (Hotels)
    HOTELBEDS_API_KEY: Optional[str] = Field(default=None)
    HOTELBEDS_SECRET: Optional[str] = Field(default=None)
    HOTELBEDS_BASE_URL: str = Field(default="https://api.test.hotelbeds.com/hotel-api/1.0")

    # Viator (Activities)
    VIATOR_API_KEY: Optional[str] = Field(default=None)
    
    # Legacy / Internal Services (Deprecated)
    FLIGHTS_BASE_URL: Optional[str] = Field(default=None)
    HOTELS_BASE_URL: Optional[str] = Field(default=None)
    ACTIVITIES_BASE_URL: Optional[str] = Field(default=None)

    # Amadeus (Transfers, Flights, Hotels)
    AMADEUS_API_KEY: Optional[str] = Field(default=None)
    AMADEUS_API_SECRET: Optional[str] = Field(default=None)

    # ----------------------------
    # HTTP & Execution Settings
    # ----------------------------
    HTTP_TIMEOUT: int = Field(default=25, description="Timeout for external HTTP calls")
    HTTP_RETRIES: int = Field(default=2, description="Retry attempts for HTTP calls")
    REQUEST_TIMEOUT: int = Field(default=25, description="Generic request timeout for APIs")

    # ----------------------------
    # Feature Flags
    # ----------------------------
    VOICE_ENABLED: bool = Field(default=True)
    STREAMING_ENABLED: bool = Field(default=True)

    # ----------------------------
    # Internal / UI Behavior
    # ----------------------------
    TYPING_DELAY_MS: int = Field(
        default=300,
        description="Artificial typing delay for UI typing indicators"
    )

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


# Singleton settings instance
settings = Settings()
