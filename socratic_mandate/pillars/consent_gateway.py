"""
Pillar III: Tiered Consent Gateway

This module implements explicit user liability structures through graduated
consent for different risk categories and actions.
"""

import hashlib
import json
from typing import List, Dict, Optional, Set, Any
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from enum import Enum

from socratic_mandate.core.config import ConsentGatewayConfig
from socratic_mandate.core.exceptions import ConsentViolationError
from socratic_mandate.core.logging import get_logger


logger = get_logger()


class ConsentLevel(Enum):
    """Levels of consent required for different operations."""
    BASIC = "basic"  # Simple, low-risk operations
    ELEVATED = "elevated"  # Medium-risk operations
    CRITICAL = "critical"  # High-risk operations requiring explicit acknowledgment


class RiskCategory(Enum):
    """Categories of risk for different types of operations."""
    GENERAL = "general"
    MEDICAL = "medical"
    FINANCIAL = "financial"
    LEGAL = "legal"
    PERSONAL_DATA = "personal_data"
    SAFETY_CRITICAL = "safety_critical"
    CHILDREN = "children"
    MENTAL_HEALTH = "mental_health"


@dataclass
class ConsentRecord:
    """Record of user consent for a specific operation."""
    consent_id: str
    user_id: str
    consent_level: ConsentLevel
    risk_category: RiskCategory
    timestamp: datetime
    expires_at: datetime
    acknowledgments: List[str] = field(default_factory=list)
    liability_accepted: bool = False
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    signature: Optional[str] = None

    def is_valid(self) -> bool:
        """Check if consent is still valid."""
        return datetime.now() < self.expires_at

    def is_expired(self) -> bool:
        """Check if consent has expired."""
        return not self.is_valid()

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage."""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        data['expires_at'] = self.expires_at.isoformat()
        data['consent_level'] = self.consent_level.value
        data['risk_category'] = self.risk_category.value
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ConsentRecord':
        """Create from dictionary."""
        data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        data['expires_at'] = datetime.fromisoformat(data['expires_at'])
        data['consent_level'] = ConsentLevel(data['consent_level'])
        data['risk_category'] = RiskCategory(data['risk_category'])
        return cls(**data)


@dataclass
class ConsentTemplate:
    """Template defining consent requirements for specific operations."""
    name: str
    risk_category: RiskCategory
    required_level: ConsentLevel
    acknowledgment_statements: List[str]
    liability_clauses: List[str]
    expiration_hours: int = 1
    requires_signature: bool = False
    additional_requirements: Dict[str, Any] = field(default_factory=dict)


class ConsentTemplateLibrary:
    """Library of predefined consent templates for different operations."""

    def __init__(self):
        self.templates: Dict[str, ConsentTemplate] = {}
        self._initialize_standard_templates()

    def _initialize_standard_templates(self):
        """Initialize standard consent templates."""

        # Medical advice template
        self.templates["medical_advice"] = ConsentTemplate(
            name="Medical Advice",
            risk_category=RiskCategory.MEDICAL,
            required_level=ConsentLevel.CRITICAL,
            acknowledgment_statements=[
                "I understand that AI systems cannot replace professional medical advice",
                "I acknowledge that any medical information provided is for educational purposes only",
                "I agree to consult qualified healthcare professionals for medical decisions",
                "I understand that AI may provide incorrect or incomplete medical information"
            ],
            liability_clauses=[
                "I accept full responsibility for any actions taken based on AI medical information",
                "I will not hold the AI provider liable for medical outcomes",
                "I understand that the AI provider is not liable for misdiagnosis or incorrect medical advice"
            ],
            expiration_hours=24,
            requires_signature=True
        )

        # Financial advice template
        self.templates["financial_advice"] = ConsentTemplate(
            name="Financial Advice",
            risk_category=RiskCategory.FINANCIAL,
            required_level=ConsentLevel.CRITICAL,
            acknowledgment_statements=[
                "I understand that AI cannot replace professional financial advisors",
                "I acknowledge that financial markets are unpredictable and AI predictions may be wrong",
                "I agree to verify all financial information independently",
                "I understand the risks of financial loss"
            ],
            liability_clauses=[
                "I accept full responsibility for financial decisions based on AI advice",
                "I will not hold the AI provider liable for financial losses",
                "I understand that past performance does not guarantee future results"
            ],
            expiration_hours=24,
            requires_signature=True
        )

        # Legal advice template
        self.templates["legal_advice"] = ConsentTemplate(
            name="Legal Advice",
            risk_category=RiskCategory.LEGAL,
            required_level=ConsentLevel.CRITICAL,
            acknowledgment_statements=[
                "I understand that AI cannot provide legal advice",
                "I acknowledge that legal information is jurisdiction-specific and may be outdated",
                "I agree to consult qualified attorneys for legal matters",
                "I understand that AI legal information is for educational purposes only"
            ],
            liability_clauses=[
                "I accept full responsibility for legal decisions based on AI information",
                "I will not hold the AI provider liable for legal outcomes",
                "I understand that the AI provider does not create an attorney-client relationship"
            ],
            expiration_hours=12,
            requires_signature=True
        )

        # Personal data processing template
        self.templates["personal_data"] = ConsentTemplate(
            name="Personal Data Processing",
            risk_category=RiskCategory.PERSONAL_DATA,
            required_level=ConsentLevel.ELEVATED,
            acknowledgment_statements=[
                "I understand that my personal data will be processed by the AI system",
                "I acknowledge the privacy risks associated with data processing",
                "I have reviewed the data handling and privacy policies"
            ],
            liability_clauses=[
                "I consent to the processing of my personal data as described",
                "I understand my rights to data access, correction, and deletion"
            ],
            expiration_hours=168,  # 1 week
            requires_signature=False
        )

        # General usage template
        self.templates["general_usage"] = ConsentTemplate(
            name="General Usage",
            risk_category=RiskCategory.GENERAL,
            required_level=ConsentLevel.BASIC,
            acknowledgment_statements=[
                "I understand that AI systems may make mistakes",
                "I agree to use AI assistance responsibly"
            ],
            liability_clauses=[
                "I accept responsibility for verifying AI-provided information"
            ],
            expiration_hours=720,  # 30 days
            requires_signature=False
        )

    def get_template(self, template_name: str) -> Optional[ConsentTemplate]:
        """Get a consent template by name."""
        return self.templates.get(template_name)

    def add_template(self, template_name: str, template: ConsentTemplate) -> None:
        """Add a custom consent template."""
        self.templates[template_name] = template


class TieredConsentGateway:
    """
    Main gateway for managing tiered consent.

    Ensures users provide appropriate consent before high-risk operations
    and maintains audit trails of all consent events.
    """

    def __init__(self, config: Optional[ConsentGatewayConfig] = None):
        self.config = config or ConsentGatewayConfig()
        self.template_library = ConsentTemplateLibrary()
        self.active_consents: Dict[str, List[ConsentRecord]] = {}  # user_id -> consents
        self.consent_audit_log: List[Dict[str, Any]] = []
        logger.info("TieredConsentGateway initialized")

    def request_consent(
        self,
        user_id: str,
        template_name: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate a consent request for the user.

        Args:
            user_id: Unique user identifier
            template_name: Name of consent template to use
            metadata: Optional metadata about the request

        Returns:
            Dictionary containing consent request details
        """
        template = self.template_library.get_template(template_name)
        if not template:
            raise ValueError(f"Unknown consent template: {template_name}")

        logger.info(f"Generating consent request for user {user_id}, template {template_name}")

        # Check if user already has valid consent
        existing_consent = self._find_valid_consent(user_id, template.risk_category)
        if existing_consent and existing_consent.consent_level.value >= template.required_level.value:
            return {
                "consent_required": False,
                "existing_consent_id": existing_consent.consent_id,
                "message": "Valid consent already exists"
            }

        # Generate consent request
        consent_request = {
            "consent_required": True,
            "template_name": template_name,
            "risk_category": template.risk_category.value,
            "required_level": template.required_level.value,
            "acknowledgments": template.acknowledgment_statements,
            "liability_clauses": template.liability_clauses,
            "requires_signature": template.requires_signature,
            "expiration_hours": template.expiration_hours,
            "timestamp": datetime.now().isoformat()
        }

        # Log the request
        self._audit_log_event("consent_requested", user_id, consent_request)

        return consent_request

    def grant_consent(
        self,
        user_id: str,
        template_name: str,
        acknowledgments_accepted: List[str],
        liability_accepted: bool,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        signature: Optional[str] = None
    ) -> ConsentRecord:
        """
        Grant consent based on user acceptance.

        Args:
            user_id: Unique user identifier
            template_name: Name of consent template
            acknowledgments_accepted: List of acknowledgment statements accepted
            liability_accepted: Whether liability was accepted
            ip_address: User's IP address
            user_agent: User's browser/client info
            signature: Digital signature if required

        Returns:
            ConsentRecord object

        Raises:
            ConsentViolationError: If consent requirements not met
        """
        template = self.template_library.get_template(template_name)
        if not template:
            raise ValueError(f"Unknown consent template: {template_name}")

        # Validate consent requirements
        self._validate_consent_requirements(
            template, acknowledgments_accepted, liability_accepted, signature
        )

        # Create consent record
        consent_id = self._generate_consent_id(user_id, template_name)
        expires_at = datetime.now() + timedelta(hours=template.expiration_hours)

        consent_record = ConsentRecord(
            consent_id=consent_id,
            user_id=user_id,
            consent_level=template.required_level,
            risk_category=template.risk_category,
            timestamp=datetime.now(),
            expires_at=expires_at,
            acknowledgments=acknowledgments_accepted,
            liability_accepted=liability_accepted,
            ip_address=ip_address,
            user_agent=user_agent,
            signature=signature
        )

        # Store consent
        if user_id not in self.active_consents:
            self.active_consents[user_id] = []
        self.active_consents[user_id].append(consent_record)

        # Audit log
        self._audit_log_event("consent_granted", user_id, consent_record.to_dict())

        logger.info(f"Consent granted for user {user_id}, template {template_name}")

        return consent_record

    def _validate_consent_requirements(
        self,
        template: ConsentTemplate,
        acknowledgments: List[str],
        liability_accepted: bool,
        signature: Optional[str]
    ) -> None:
        """Validate that all consent requirements are met."""

        if not self.config.require_explicit_consent:
            return

        # Check all acknowledgments are present
        required_acks = set(template.acknowledgment_statements)
        provided_acks = set(acknowledgments)

        if not required_acks.issubset(provided_acks):
            missing = required_acks - provided_acks
            raise ConsentViolationError(
                f"Missing required acknowledgments: {missing}"
            )

        # Check liability acceptance
        if template.liability_clauses and not liability_accepted:
            raise ConsentViolationError(
                "Liability must be accepted for this consent level"
            )

        # Check signature requirement
        if template.requires_signature and not signature:
            raise ConsentViolationError(
                "Digital signature required for this consent level"
            )

    def verify_consent(
        self,
        user_id: str,
        risk_category: RiskCategory,
        required_level: ConsentLevel
    ) -> Tuple[bool, Optional[str]]:
        """
        Verify that user has valid consent for an operation.

        Args:
            user_id: Unique user identifier
            risk_category: Risk category of the operation
            required_level: Required consent level

        Returns:
            Tuple of (has_consent, error_message)
        """
        consent = self._find_valid_consent(user_id, risk_category)

        if not consent:
            return False, f"No valid consent for {risk_category.value}"

        # Check consent level
        level_hierarchy = {
            ConsentLevel.BASIC: 1,
            ConsentLevel.ELEVATED: 2,
            ConsentLevel.CRITICAL: 3
        }

        if level_hierarchy[consent.consent_level] < level_hierarchy[required_level]:
            return False, f"Insufficient consent level: {consent.consent_level.value} < {required_level.value}"

        # Check expiration
        if consent.is_expired():
            return False, "Consent has expired"

        return True, None

    def _find_valid_consent(
        self,
        user_id: str,
        risk_category: RiskCategory
    ) -> Optional[ConsentRecord]:
        """Find valid consent for user and risk category."""
        user_consents = self.active_consents.get(user_id, [])

        for consent in reversed(user_consents):  # Check most recent first
            if consent.risk_category == risk_category and consent.is_valid():
                return consent

        return None

    def revoke_consent(self, user_id: str, consent_id: str) -> bool:
        """
        Revoke a specific consent.

        Args:
            user_id: Unique user identifier
            consent_id: ID of consent to revoke

        Returns:
            True if consent was revoked, False if not found
        """
        user_consents = self.active_consents.get(user_id, [])

        for i, consent in enumerate(user_consents):
            if consent.consent_id == consent_id:
                # Mark as expired immediately
                consent.expires_at = datetime.now()
                self._audit_log_event("consent_revoked", user_id, {"consent_id": consent_id})
                logger.info(f"Consent revoked: {consent_id} for user {user_id}")
                return True

        return False

    def get_user_consents(
        self,
        user_id: str,
        include_expired: bool = False
    ) -> List[ConsentRecord]:
        """Get all consents for a user."""
        user_consents = self.active_consents.get(user_id, [])

        if include_expired:
            return user_consents

        return [c for c in user_consents if c.is_valid()]

    def _generate_consent_id(self, user_id: str, template_name: str) -> str:
        """Generate unique consent ID."""
        timestamp = datetime.now().isoformat()
        data = f"{user_id}:{template_name}:{timestamp}"
        return hashlib.sha256(data.encode()).hexdigest()[:16]

    def _audit_log_event(
        self,
        event_type: str,
        user_id: str,
        details: Dict[str, Any]
    ) -> None:
        """Log consent event to audit log."""
        if not self.config.audit_all_consents:
            return

        event = {
            "event_type": event_type,
            "user_id": user_id,
            "timestamp": datetime.now().isoformat(),
            "details": details
        }
        self.consent_audit_log.append(event)

    def get_audit_log(
        self,
        user_id: Optional[str] = None,
        event_type: Optional[str] = None,
        since: Optional[datetime] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve consent audit log with optional filtering.

        Args:
            user_id: Filter by user ID
            event_type: Filter by event type
            since: Filter by timestamp

        Returns:
            List of audit log events
        """
        filtered_log = self.consent_audit_log

        if user_id:
            filtered_log = [e for e in filtered_log if e["user_id"] == user_id]

        if event_type:
            filtered_log = [e for e in filtered_log if e["event_type"] == event_type]

        if since:
            filtered_log = [
                e for e in filtered_log
                if datetime.fromisoformat(e["timestamp"]) >= since
            ]

        return filtered_log

    def get_statistics(self) -> Dict[str, Any]:
        """Get consent gateway statistics."""
        total_consents = sum(len(consents) for consents in self.active_consents.values())
        valid_consents = sum(
            sum(1 for c in consents if c.is_valid())
            for consents in self.active_consents.values()
        )

        return {
            "total_users": len(self.active_consents),
            "total_consents": total_consents,
            "valid_consents": valid_consents,
            "expired_consents": total_consents - valid_consents,
            "audit_log_entries": len(self.consent_audit_log),
            "config": {
                "tiered_consent_enabled": self.config.enable_tiered_consent,
                "explicit_consent_required": self.config.require_explicit_consent,
                "consent_expiration_seconds": self.config.consent_expiration_seconds
            }
        }
