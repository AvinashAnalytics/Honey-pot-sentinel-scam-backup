# ═══════════════════════════════════════════════════════════════════════════════
# File: app/utils/logger.py
# Description: Structured logging setup
# ═══════════════════════════════════════════════════════════════════════════════

"""Logging configuration for the Scam Honeypot System."""

import logging
import sys
from datetime import datetime
from typing import Any

from app.config import settings


def setup_logging():
    """Configure logging for the application."""
    level = logging.DEBUG if settings.DEBUG else logging.INFO
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    root_logger.addHandler(console_handler)
    
    # Reduce noise from external libraries
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("openai").setLevel(logging.WARNING)
    logging.getLogger("anthropic").setLevel(logging.WARNING)
    
    return root_logger


def get_logger(name: str) -> logging.Logger:
    """Get a logger with the given name."""
    return logging.getLogger(name)


class AgentLogger:
    """
    Specialized logger for agent activities.
    Provides structured logging for agent operations.
    """
    
    def __init__(self, agent_name: str):
        self.logger = logging.getLogger(f"agent.{agent_name}")
        self.agent_name = agent_name
    
    def info(self, message: str, **kwargs):
        """Log info level message."""
        extra = self._format_extra(kwargs)
        self.logger.info(f"{message} {extra}")
    
    def debug(self, message: str, **kwargs):
        """Log debug level message."""
        extra = self._format_extra(kwargs)
        self.logger.debug(f"{message} {extra}")
    
    def warning(self, message: str, **kwargs):
        """Log warning level message."""
        extra = self._format_extra(kwargs)
        self.logger.warning(f"{message} {extra}")
    
    def error(self, message: str, **kwargs):
        """Log error level message."""
        extra = self._format_extra(kwargs)
        self.logger.error(f"{message} {extra}")
    
    def _format_extra(self, kwargs: dict) -> str:
        """Format extra context for logging."""
        if not kwargs:
            return ""
        parts = [f"{k}={v}" for k, v in kwargs.items()]
        return f"[{', '.join(parts)}]"
