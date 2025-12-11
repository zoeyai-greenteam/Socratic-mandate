"""
Socratic Mandate: A Framework for AI Safety and Accountability

The Socratic Mandate provides a comprehensive five-pillar approach to AI safety:
- Pillars I & II: Human Cognitive Resilience
- Pillar III: Tiered Consent Gateway
- Pillar IV: Zero-Trust Data Exclusivity
- Pillar V: Mandatory Organizational Accountability
"""

__version__ = "1.0.0"
__author__ = "Nicholas Reid Angell"

from socratic_mandate.pillars.cognitive_resilience import (
    CognitiveResilienceEngine,
    EpistemicHumilityModule,
    FrictionToTrustProtocol,
)
from socratic_mandate.pillars.consent_gateway import (
    TieredConsentGateway,
    ConsentLevel,
    RiskCategory,
)
from socratic_mandate.pillars.zero_trust_data import (
    InputLayerFirewall,
    ImmutableComplianceLog,
    DataExclusivityEngine,
)
from socratic_mandate.pillars.organizational_accountability import (
    AutomaticEscalationSystem,
    IncidentRouter,
    AccountabilityEngine,
)

__all__ = [
    "CognitiveResilienceEngine",
    "EpistemicHumilityModule",
    "FrictionToTrustProtocol",
    "TieredConsentGateway",
    "ConsentLevel",
    "RiskCategory",
    "InputLayerFirewall",
    "ImmutableComplianceLog",
    "DataExclusivityEngine",
    "AutomaticEscalationSystem",
    "IncidentRouter",
    "AccountabilityEngine",
]
