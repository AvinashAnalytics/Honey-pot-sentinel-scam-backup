# ═══════════════════════════════════════════════════════════════════════════════
# File: app/config.py
# Description: Application configuration using Pydantic Settings
# ═══════════════════════════════════════════════════════════════════════════════

"""Configuration management for the Scam Honeypot System."""

from pydantic_settings import BaseSettings
from typing import Optional
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # ─────────────────────────────────────────────────────────────────────────
    # Application Settings
    # ─────────────────────────────────────────────────────────────────────────
    APP_NAME: str = "Scam Honeypot API"
    VERSION: str = "2.0.0"
    DEBUG: bool = False
    
    # ─────────────────────────────────────────────────────────────────────────
    # LLM Configuration
    # ─────────────────────────────────────────────────────────────────────────
    LLM_PROVIDER: str = "groq"  # "openai", "anthropic", "groq", "openrouter"
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    GROQ_API_KEY: Optional[str] = None
    OPENROUTER_API_KEY: Optional[str] = None
    
    # Model names
    GPT_MODEL: str = "gpt-4-turbo-preview"
    CLAUDE_MODEL: str = "claude-3-sonnet-20240229"
    GROQ_MODEL: str = "llama-3.1-70b-versatile"  # Fast and free!
    OPENROUTER_MODEL: str = "meta-llama/llama-3.1-70b-instruct"
    
    # LLM parameters
    LLM_TEMPERATURE: float = 0.7
    LLM_MAX_TOKENS: int = 500
    
    # ─────────────────────────────────────────────────────────────────────────
    # Conversation Settings
    # ─────────────────────────────────────────────────────────────────────────
    MAX_CONVERSATION_LENGTH: int = 50
    CONVERSATION_TTL_HOURS: int = 24
    
    # ─────────────────────────────────────────────────────────────────────────
    # Rate Limiting
    # ─────────────────────────────────────────────────────────────────────────
    RATE_LIMIT_PER_MINUTE: int = 60
    
    # ─────────────────────────────────────────────────────────────────────────
    # Feature Flags
    # ─────────────────────────────────────────────────────────────────────────
    ENABLE_LLM_DETECTION: bool = True  # Use LLM for scam detection
    ENABLE_LLM_RESPONSES: bool = True  # Use LLM for response generation
    ENABLE_THREAT_INTELLIGENCE: bool = True
    ENABLE_LAW_ENFORCEMENT_API: bool = True
    
    # ─────────────────────────────────────────────────────────────────────────
    # Compliance & Ethics (DPDP Act 2023)
    # ─────────────────────────────────────────────────────────────────────────
    SANDBOX_MODE: bool = True       # Isolates system from real banking networks
    ANONYMIZE_LOGS: bool = True     # Masks PII in logs for privacy standards
    SYNTHETIC_DATA_ONLY: bool = True # Enforces use of fake victim profiles
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
