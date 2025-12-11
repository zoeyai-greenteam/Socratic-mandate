"""Custom exceptions for Socratic Mandate framework."""


class SocraticMandateException(Exception):
    """Base exception for all Socratic Mandate errors."""
    pass


class ConsentViolationError(SocraticMandateException):
    """Raised when an action is attempted without proper consent."""
    pass


class DataExclusivityError(SocraticMandateException):
    """Raised when data exclusivity rules are violated."""
    pass


class EscalationError(SocraticMandateException):
    """Raised when automatic escalation fails or is blocked."""
    pass


class CognitiveResilienceError(SocraticMandateException):
    """Raised when cognitive resilience checks fail."""
    pass


class FirewallViolationError(DataExclusivityError):
    """Raised when input layer firewall detects a violation."""
    pass


class ImmutabilityViolationError(DataExclusivityError):
    """Raised when immutable logs are tampered with."""
    pass
