"""Core functionality for Socratic Mandate framework."""

from socratic_mandate.core.config import Config
from socratic_mandate.core.exceptions import (
    SocraticMandateException,
    ConsentViolationError,
    DataExclusivityError,
    EscalationError,
)

__all__ = [
    "Config",
    "SocraticMandateException",
    "ConsentViolationError",
    "DataExclusivityError",
    "EscalationError",
]
