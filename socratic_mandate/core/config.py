"""Configuration management for Socratic Mandate framework."""

import json
import os
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Any
from pathlib import Path


@dataclass
class CognitiveResilienceConfig:
    """Configuration for Pillars I & II: Human Cognitive Resilience."""

    enable_epistemic_humility: bool = True
    enable_friction_protocol: bool = True
    uncertainty_threshold: float = 0.3
    friction_triggers: List[str] = field(default_factory=lambda: [
        "high_stakes", "uncertain", "critical_decision"
    ])
    socratic_question_depth: int = 3
    automation_bias_detection: bool = True


@dataclass
class ConsentGatewayConfig:
    """Configuration for Pillar III: Tiered Consent Gateway."""

    enable_tiered_consent: bool = True
    require_explicit_consent: bool = True
    consent_expiration_seconds: int = 3600
    high_risk_categories: List[str] = field(default_factory=lambda: [
        "medical", "financial", "legal", "personal_data"
    ])
    audit_all_consents: bool = True


@dataclass
class ZeroTrustDataConfig:
    """Configuration for Pillar IV: Zero-Trust Data Exclusivity."""

    enable_input_firewall: bool = True
    enable_immutable_logs: bool = True
    block_unauthorized_data: bool = True
    log_retention_days: int = 2555  # 7 years
    encryption_enabled: bool = True
    pii_detection_enabled: bool = True
    geolocation_blocking: bool = True


@dataclass
class OrganizationalAccountabilityConfig:
    """Configuration for Pillar V: Mandatory Organizational Accountability."""

    enable_auto_escalation: bool = True
    bypass_human_obstruction: bool = True
    escalation_timeout_seconds: int = 3600
    regulatory_endpoints: List[str] = field(default_factory=list)
    incident_severity_threshold: str = "medium"
    transparency_required: bool = True


@dataclass
class Config:
    """Master configuration for Socratic Mandate framework."""

    cognitive_resilience: CognitiveResilienceConfig = field(
        default_factory=CognitiveResilienceConfig
    )
    consent_gateway: ConsentGatewayConfig = field(
        default_factory=ConsentGatewayConfig
    )
    zero_trust_data: ZeroTrustDataConfig = field(
        default_factory=ZeroTrustDataConfig
    )
    organizational_accountability: OrganizationalAccountabilityConfig = field(
        default_factory=OrganizationalAccountabilityConfig
    )

    # Global settings
    debug_mode: bool = False
    strict_mode: bool = True
    log_level: str = "INFO"

    @classmethod
    def from_file(cls, filepath: str) -> "Config":
        """Load configuration from JSON file."""
        with open(filepath, 'r') as f:
            data = json.load(f)

        return cls(
            cognitive_resilience=CognitiveResilienceConfig(**data.get('cognitive_resilience', {})),
            consent_gateway=ConsentGatewayConfig(**data.get('consent_gateway', {})),
            zero_trust_data=ZeroTrustDataConfig(**data.get('zero_trust_data', {})),
            organizational_accountability=OrganizationalAccountabilityConfig(
                **data.get('organizational_accountability', {})
            ),
            debug_mode=data.get('debug_mode', False),
            strict_mode=data.get('strict_mode', True),
            log_level=data.get('log_level', 'INFO'),
        )

    def to_file(self, filepath: str) -> None:
        """Save configuration to JSON file."""
        with open(filepath, 'w') as f:
            json.dump(asdict(self), f, indent=2)

    @classmethod
    def from_env(cls) -> "Config":
        """Load configuration from environment variables."""
        config = cls()

        # Override with environment variables if present
        if os.getenv('SM_DEBUG_MODE'):
            config.debug_mode = os.getenv('SM_DEBUG_MODE').lower() == 'true'

        if os.getenv('SM_STRICT_MODE'):
            config.strict_mode = os.getenv('SM_STRICT_MODE').lower() == 'true'

        if os.getenv('SM_LOG_LEVEL'):
            config.log_level = os.getenv('SM_LOG_LEVEL')

        return config
