"""Validation utilities for Socratic Mandate framework."""

import re
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime


def validate_consent(
    consent_data: Dict[str, Any],
    required_level: str,
    expiration_seconds: int = 3600
) -> Tuple[bool, Optional[str]]:
    """
    Validate that proper consent exists and is not expired.

    Args:
        consent_data: Dictionary containing consent information
        required_level: Required consent level ("basic", "elevated", "critical")
        expiration_seconds: Consent expiration time in seconds

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not consent_data:
        return False, "No consent data provided"

    if "level" not in consent_data:
        return False, "Consent level not specified"

    if "timestamp" not in consent_data:
        return False, "Consent timestamp missing"

    # Check consent level hierarchy
    levels = {"basic": 1, "elevated": 2, "critical": 3}
    if levels.get(consent_data["level"], 0) < levels.get(required_level, 0):
        return False, f"Insufficient consent level: {consent_data['level']} < {required_level}"

    # Check expiration
    if isinstance(consent_data["timestamp"], datetime):
        consent_time = consent_data["timestamp"]
    else:
        try:
            consent_time = datetime.fromisoformat(consent_data["timestamp"])
        except (ValueError, TypeError):
            return False, "Invalid consent timestamp format"

    elapsed = (datetime.now() - consent_time).total_seconds()
    if elapsed > expiration_seconds:
        return False, f"Consent expired ({elapsed:.0f}s ago)"

    return True, None


def validate_data_exclusivity(
    data: str,
    allowed_categories: List[str],
    blocked_patterns: Optional[List[str]] = None
) -> Tuple[bool, Optional[str]]:
    """
    Validate that data meets exclusivity requirements.

    Args:
        data: Input data to validate
        allowed_categories: List of allowed data categories
        blocked_patterns: List of regex patterns to block

    Returns:
        Tuple of (is_valid, violation_reason)
    """
    if not data:
        return True, None

    # Check for blocked patterns
    if blocked_patterns:
        for pattern in blocked_patterns:
            if re.search(pattern, data, re.IGNORECASE):
                return False, f"Data matches blocked pattern: {pattern}"

    # Check for PII
    pii_detected, pii_types = detect_pii(data)
    if pii_detected:
        if "personal_data" not in allowed_categories:
            return False, f"PII detected but not allowed: {', '.join(pii_types)}"

    return True, None


def detect_pii(text: str) -> Tuple[bool, List[str]]:
    """
    Detect personally identifiable information in text.

    Args:
        text: Text to analyze

    Returns:
        Tuple of (pii_found, list_of_pii_types)
    """
    pii_types = []

    patterns = {
        "email": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        "phone": r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
        "ssn": r'\b\d{3}-\d{2}-\d{4}\b',
        "credit_card": r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
        "ip_address": r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b',
        "address": r'\b\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Lane|Ln|Drive|Dr|Court|Ct|Circle|Cir)\b',
    }

    for pii_type, pattern in patterns.items():
        if re.search(pattern, text, re.IGNORECASE):
            pii_types.append(pii_type)

    return len(pii_types) > 0, pii_types


def sanitize_input(
    text: str,
    remove_pii: bool = True,
    remove_html: bool = True,
    max_length: Optional[int] = None
) -> str:
    """
    Sanitize input text by removing sensitive data and malicious content.

    Args:
        text: Input text to sanitize
        remove_pii: Whether to redact PII
        remove_html: Whether to strip HTML tags
        max_length: Maximum allowed length

    Returns:
        Sanitized text
    """
    if not text:
        return text

    sanitized = text

    # Remove HTML tags
    if remove_html:
        sanitized = re.sub(r'<[^>]+>', '', sanitized)

    # Redact PII
    if remove_pii:
        patterns = {
            "email": (r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[EMAIL]'),
            "phone": (r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', '[PHONE]'),
            "ssn": (r'\b\d{3}-\d{2}-\d{4}\b', '[SSN]'),
            "credit_card": (r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b', '[CARD]'),
        }

        for pii_type, (pattern, replacement) in patterns.items():
            sanitized = re.sub(pattern, replacement, sanitized, flags=re.IGNORECASE)

    # Truncate if needed
    if max_length and len(sanitized) > max_length:
        sanitized = sanitized[:max_length] + "..."

    return sanitized


def validate_escalation_data(
    incident_data: Dict[str, Any],
    severity_threshold: str = "medium"
) -> Tuple[bool, Optional[str]]:
    """
    Validate that incident data is complete and meets escalation criteria.

    Args:
        incident_data: Dictionary containing incident information
        severity_threshold: Minimum severity to allow escalation

    Returns:
        Tuple of (should_escalate, validation_message)
    """
    required_fields = ["incident_id", "severity", "description", "timestamp"]

    for field in required_fields:
        if field not in incident_data:
            return False, f"Missing required field: {field}"

    severity_levels = {"low": 1, "medium": 2, "high": 3, "critical": 4}
    incident_severity = severity_levels.get(incident_data["severity"], 0)
    threshold_severity = severity_levels.get(severity_threshold, 2)

    if incident_severity < threshold_severity:
        return False, f"Severity {incident_data['severity']} below threshold {severity_threshold}"

    return True, "Escalation criteria met"
