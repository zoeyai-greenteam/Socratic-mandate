"""Logging utilities for Socratic Mandate framework."""

import logging
import sys
from typing import Optional
from pathlib import Path


class SocraticMandateLogger:
    """Centralized logging for Socratic Mandate operations."""

    _instance: Optional['SocraticMandateLogger'] = None
    _logger: Optional[logging.Logger] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._logger is None:
            self._setup_logger()

    def _setup_logger(self, level: str = "INFO", log_file: Optional[str] = None):
        """Setup the logger with handlers."""
        self._logger = logging.getLogger("SocraticMandate")
        self._logger.setLevel(getattr(logging, level))

        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )

        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        self._logger.addHandler(console_handler)

        # File handler (optional)
        if log_file:
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(formatter)
            self._logger.addHandler(file_handler)

    def get_logger(self) -> logging.Logger:
        """Get the logger instance."""
        return self._logger

    def set_level(self, level: str):
        """Set logging level."""
        self._logger.setLevel(getattr(logging, level))


def get_logger() -> logging.Logger:
    """Get the Socratic Mandate logger instance."""
    return SocraticMandateLogger().get_logger()
