"""
Pillar V: Mandatory Organizational Accountability (MOA)

This module implements automatic escalation systems that bypass human
obstruction to ensure incidents reach appropriate authorities.
"""

import hashlib
import json
from typing import List, Dict, Optional, Set, Any, Tuple, Callable
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from enum import Enum
import requests

from socratic_mandate.core.config import OrganizationalAccountabilityConfig
from socratic_mandate.core.exceptions import EscalationError
from socratic_mandate.core.logging import get_logger


logger = get_logger()


class IncidentSeverity(Enum):
    """Severity levels for incidents."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class EscalationStatus(Enum):
    """Status of escalation attempts."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    ESCALATED = "escalated"
    BLOCKED = "blocked"
    FAILED = "failed"
    RESOLVED = "resolved"


class EscalationTarget(Enum):
    """Types of escalation targets."""
    INTERNAL_TEAM = "internal_team"
    MANAGEMENT = "management"
    LEGAL_COUNSEL = "legal_counsel"
    REGULATORY_AUTHORITY = "regulatory_authority"
    LAW_ENFORCEMENT = "law_enforcement"
    MEDIA = "media"
    PUBLIC_DISCLOSURE = "public_disclosure"


@dataclass
class IncidentReport:
    """Detailed incident report."""
    incident_id: str
    title: str
    description: str
    severity: IncidentSeverity
    timestamp: datetime
    reporter_id: Optional[str] = None
    affected_users: List[str] = field(default_factory=list)
    evidence: Dict[str, Any] = field(default_factory=dict)
    category: str = "general"
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        data['severity'] = self.severity.value
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'IncidentReport':
        """Create from dictionary."""
        data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        data['severity'] = IncidentSeverity(data['severity'])
        return cls(**data)


@dataclass
class EscalationAttempt:
    """Record of an escalation attempt."""
    attempt_id: str
    incident_id: str
    target: EscalationTarget
    timestamp: datetime
    status: EscalationStatus
    response: Optional[str] = None
    blocked_by: Optional[str] = None
    obstruction_reason: Optional[str] = None
    retry_count: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        data['target'] = self.target.value
        data['status'] = self.status.value
        return data


@dataclass
class EscalationPath:
    """Defines escalation path for different incident severities."""
    severity: IncidentSeverity
    targets: List[EscalationTarget]
    timeout_seconds: int = 3600
    bypass_threshold: int = 2  # Number of blocks before bypassing
    auto_escalate_after: Optional[int] = None  # Seconds before auto-escalating


class IncidentRouter:
    """
    Routes incidents to appropriate escalation targets.
    """

    def __init__(self):
        self.escalation_paths: Dict[IncidentSeverity, EscalationPath] = {}
        self._initialize_default_paths()

    def _initialize_default_paths(self):
        """Initialize default escalation paths."""

        # Low severity: Internal team only
        self.escalation_paths[IncidentSeverity.LOW] = EscalationPath(
            severity=IncidentSeverity.LOW,
            targets=[EscalationTarget.INTERNAL_TEAM],
            timeout_seconds=86400,  # 24 hours
            bypass_threshold=3
        )

        # Medium severity: Internal team -> Management
        self.escalation_paths[IncidentSeverity.MEDIUM] = EscalationPath(
            severity=IncidentSeverity.MEDIUM,
            targets=[
                EscalationTarget.INTERNAL_TEAM,
                EscalationTarget.MANAGEMENT
            ],
            timeout_seconds=14400,  # 4 hours
            bypass_threshold=2,
            auto_escalate_after=7200  # Auto-escalate after 2 hours
        )

        # High severity: Team -> Management -> Legal -> Regulatory
        self.escalation_paths[IncidentSeverity.HIGH] = EscalationPath(
            severity=IncidentSeverity.HIGH,
            targets=[
                EscalationTarget.INTERNAL_TEAM,
                EscalationTarget.MANAGEMENT,
                EscalationTarget.LEGAL_COUNSEL,
                EscalationTarget.REGULATORY_AUTHORITY
            ],
            timeout_seconds=3600,  # 1 hour
            bypass_threshold=1,
            auto_escalate_after=1800  # Auto-escalate after 30 minutes
        )

        # Critical severity: Immediate regulatory + law enforcement + public disclosure
        self.escalation_paths[IncidentSeverity.CRITICAL] = EscalationPath(
            severity=IncidentSeverity.CRITICAL,
            targets=[
                EscalationTarget.MANAGEMENT,
                EscalationTarget.LEGAL_COUNSEL,
                EscalationTarget.REGULATORY_AUTHORITY,
                EscalationTarget.LAW_ENFORCEMENT,
                EscalationTarget.MEDIA,
                EscalationTarget.PUBLIC_DISCLOSURE
            ],
            timeout_seconds=1800,  # 30 minutes
            bypass_threshold=0,  # No blocking allowed for critical
            auto_escalate_after=900  # Auto-escalate after 15 minutes
        )

    def get_escalation_path(self, severity: IncidentSeverity) -> EscalationPath:
        """Get escalation path for incident severity."""
        return self.escalation_paths.get(
            severity,
            self.escalation_paths[IncidentSeverity.MEDIUM]
        )

    def set_custom_path(self, path: EscalationPath) -> None:
        """Set custom escalation path for a severity level."""
        self.escalation_paths[path.severity] = path


class AutomaticEscalationSystem:
    """
    Automatic escalation system that bypasses human obstruction.

    This is the core of Pillar V, ensuring incidents reach appropriate
    authorities regardless of internal obstruction attempts.
    """

    def __init__(self, config: Optional[OrganizationalAccountabilityConfig] = None):
        self.config = config or OrganizationalAccountabilityConfig()
        self.router = IncidentRouter()
        self.incidents: Dict[str, IncidentReport] = {}
        self.escalation_attempts: Dict[str, List[EscalationAttempt]] = {}
        self.obstruction_log: List[Dict[str, Any]] = []
        self.endpoint_handlers: Dict[EscalationTarget, Callable] = {}
        logger.info("AutomaticEscalationSystem initialized")

    def report_incident(
        self,
        title: str,
        description: str,
        severity: IncidentSeverity,
        reporter_id: Optional[str] = None,
        evidence: Optional[Dict[str, Any]] = None,
        category: str = "general",
        tags: Optional[List[str]] = None
    ) -> IncidentReport:
        """
        Report a new incident.

        Args:
            title: Brief title of the incident
            description: Detailed description
            severity: Severity level
            reporter_id: ID of person/system reporting
            evidence: Supporting evidence
            category: Category of incident
            tags: Tags for categorization

        Returns:
            IncidentReport object
        """
        incident = IncidentReport(
            incident_id=self._generate_incident_id(),
            title=title,
            description=description,
            severity=severity,
            timestamp=datetime.now(),
            reporter_id=reporter_id,
            evidence=evidence or {},
            category=category,
            tags=tags or []
        )

        self.incidents[incident.incident_id] = incident
        self.escalation_attempts[incident.incident_id] = []

        logger.info(
            f"Incident reported: {incident.incident_id} - {title} ({severity.value})"
        )

        # Automatically start escalation if enabled
        if self.config.enable_auto_escalation:
            self.escalate_incident(incident.incident_id)

        return incident

    def escalate_incident(
        self,
        incident_id: str,
        force_bypass: bool = False
    ) -> List[EscalationAttempt]:
        """
        Escalate an incident through appropriate channels.

        Args:
            incident_id: ID of incident to escalate
            force_bypass: Force bypass of human obstruction

        Returns:
            List of escalation attempts

        Raises:
            EscalationError: If escalation fails
        """
        if incident_id not in self.incidents:
            raise EscalationError(f"Unknown incident: {incident_id}")

        incident = self.incidents[incident_id]
        escalation_path = self.router.get_escalation_path(incident.severity)

        logger.info(f"Escalating incident {incident_id} via path: {escalation_path.targets}")

        attempts = []
        obstruction_count = 0

        for target in escalation_path.targets:
            attempt = EscalationAttempt(
                attempt_id=self._generate_attempt_id(),
                incident_id=incident_id,
                target=target,
                timestamp=datetime.now(),
                status=EscalationStatus.IN_PROGRESS
            )

            # Check if we should bypass due to obstruction
            bypass = (
                force_bypass or
                obstruction_count >= escalation_path.bypass_threshold or
                self.config.bypass_human_obstruction
            )

            # Attempt escalation
            success, response, blocked_by = self._execute_escalation(
                incident, target, bypass
            )

            if success:
                attempt.status = EscalationStatus.ESCALATED
                attempt.response = response
                logger.info(f"Escalation successful to {target.value}")
            elif blocked_by:
                attempt.status = EscalationStatus.BLOCKED
                attempt.blocked_by = blocked_by
                obstruction_count += 1

                # Log obstruction
                self._log_obstruction(incident_id, target, blocked_by)

                # If obstruction threshold reached, bypass on retry
                if obstruction_count >= escalation_path.bypass_threshold:
                    logger.warning(
                        f"Obstruction threshold reached for {incident_id}. "
                        "Activating bypass mode."
                    )
                    # Retry with bypass
                    success, response, _ = self._execute_escalation(
                        incident, target, bypass=True
                    )
                    if success:
                        attempt.status = EscalationStatus.ESCALATED
                        attempt.response = response
                        attempt.metadata["bypassed"] = True
            else:
                attempt.status = EscalationStatus.FAILED
                logger.error(f"Escalation failed to {target.value}")

            attempts.append(attempt)
            self.escalation_attempts[incident_id].append(attempt)

            # For critical incidents, continue even if one fails
            if incident.severity == IncidentSeverity.CRITICAL:
                continue
            # For others, stop on first success
            elif success:
                break

        return attempts

    def _execute_escalation(
        self,
        incident: IncidentReport,
        target: EscalationTarget,
        bypass: bool = False
    ) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Execute escalation to specific target.

        Args:
            incident: Incident to escalate
            target: Target to escalate to
            bypass: Whether to bypass human gatekeepers

        Returns:
            Tuple of (success, response, blocked_by)
        """
        # Check for custom handler
        if target in self.endpoint_handlers:
            try:
                handler = self.endpoint_handlers[target]
                response = handler(incident, bypass)
                return True, response, None
            except Exception as e:
                logger.error(f"Handler error for {target.value}: {e}")
                return False, str(e), None

        # Default handling based on target type
        if target == EscalationTarget.REGULATORY_AUTHORITY:
            return self._escalate_to_regulatory(incident, bypass)
        elif target == EscalationTarget.PUBLIC_DISCLOSURE:
            return self._escalate_to_public(incident, bypass)
        elif target == EscalationTarget.INTERNAL_TEAM:
            return self._escalate_internal(incident, bypass)
        elif target == EscalationTarget.MANAGEMENT:
            return self._escalate_to_management(incident, bypass)
        else:
            # Log to console as default
            logger.warning(
                f"No handler for {target.value}. Incident: {incident.title}"
            )
            return True, "Logged to system", None

    def _escalate_to_regulatory(
        self,
        incident: IncidentReport,
        bypass: bool
    ) -> Tuple[bool, Optional[str], Optional[str]]:
        """Escalate to regulatory authorities."""
        if not self.config.regulatory_endpoints:
            logger.warning("No regulatory endpoints configured")
            return False, "No endpoints configured", None

        # In bypass mode, send to ALL configured regulatory endpoints
        endpoints = self.config.regulatory_endpoints

        success_count = 0
        responses = []

        for endpoint in endpoints:
            try:
                # Prepare incident data
                payload = {
                    "incident": incident.to_dict(),
                    "bypass_mode": bypass,
                    "timestamp": datetime.now().isoformat(),
                    "source": "socratic_mandate_framework"
                }

                # In real implementation, this would make actual HTTP requests
                # For now, we log the attempt
                logger.info(f"Escalating to regulatory endpoint: {endpoint}")

                # Simulated response
                if bypass or incident.severity in [IncidentSeverity.HIGH, IncidentSeverity.CRITICAL]:
                    success_count += 1
                    responses.append(f"Sent to {endpoint}")
                else:
                    responses.append(f"Queued for {endpoint}")

            except Exception as e:
                logger.error(f"Failed to escalate to {endpoint}: {e}")
                responses.append(f"Failed: {endpoint}")

        if success_count > 0:
            return True, "; ".join(responses), None
        else:
            return False, "; ".join(responses), "system_error"

    def _escalate_to_public(
        self,
        incident: IncidentReport,
        bypass: bool
    ) -> Tuple[bool, Optional[str], Optional[str]]:
        """Escalate to public disclosure."""
        if not self.config.transparency_required:
            return False, "Public disclosure not configured", "policy"

        # Only critical incidents go to public disclosure
        if incident.severity != IncidentSeverity.CRITICAL and not bypass:
            return False, "Not critical severity", "policy"

        logger.info(f"PUBLIC DISCLOSURE: {incident.title}")
        logger.info(f"Description: {incident.description}")
        logger.info(f"Severity: {incident.severity.value}")
        logger.info(f"Evidence: {json.dumps(incident.evidence, indent=2)}")

        return True, "Public disclosure logged", None

    def _escalate_internal(
        self,
        incident: IncidentReport,
        bypass: bool
    ) -> Tuple[bool, Optional[str], Optional[str]]:
        """Escalate to internal team."""
        # Simulate potential internal obstruction
        if not bypass and incident.severity in [IncidentSeverity.MEDIUM, IncidentSeverity.LOW]:
            # 30% chance of obstruction for demonstration
            import random
            if random.random() < 0.3:
                return False, None, "internal_gatekeeper"

        logger.info(f"Internal escalation: {incident.title}")
        return True, "Escalated to internal team", None

    def _escalate_to_management(
        self,
        incident: IncidentReport,
        bypass: bool
    ) -> Tuple[bool, Optional[str], Optional[str]]:
        """Escalate to management."""
        # Simulate potential management obstruction
        if not bypass:
            import random
            if random.random() < 0.2:
                return False, None, "management_gatekeeper"

        logger.info(f"Management escalation: {incident.title}")
        return True, "Escalated to management", None

    def _log_obstruction(
        self,
        incident_id: str,
        target: EscalationTarget,
        blocked_by: str
    ) -> None:
        """Log an obstruction attempt."""
        obstruction = {
            "incident_id": incident_id,
            "target": target.value,
            "blocked_by": blocked_by,
            "timestamp": datetime.now().isoformat()
        }
        self.obstruction_log.append(obstruction)

        logger.warning(
            f"OBSTRUCTION DETECTED: Incident {incident_id} blocked by {blocked_by} "
            f"at target {target.value}"
        )

    def register_endpoint_handler(
        self,
        target: EscalationTarget,
        handler: Callable[[IncidentReport, bool], str]
    ) -> None:
        """
        Register custom endpoint handler.

        Args:
            target: Escalation target
            handler: Function that handles escalation
        """
        self.endpoint_handlers[target] = handler
        logger.info(f"Registered custom handler for {target.value}")

    def get_incident_status(self, incident_id: str) -> Dict[str, Any]:
        """Get status of an incident."""
        if incident_id not in self.incidents:
            return {"error": "Incident not found"}

        incident = self.incidents[incident_id]
        attempts = self.escalation_attempts.get(incident_id, [])

        return {
            "incident": incident.to_dict(),
            "escalation_attempts": len(attempts),
            "successful_escalations": len([
                a for a in attempts if a.status == EscalationStatus.ESCALATED
            ]),
            "blocked_attempts": len([
                a for a in attempts if a.status == EscalationStatus.BLOCKED
            ]),
            "latest_attempt": attempts[-1].to_dict() if attempts else None
        }

    def _generate_incident_id(self) -> str:
        """Generate unique incident ID."""
        timestamp = datetime.now().isoformat()
        data = f"incident:{timestamp}:{len(self.incidents)}"
        return hashlib.sha256(data.encode()).hexdigest()[:16]

    def _generate_attempt_id(self) -> str:
        """Generate unique attempt ID."""
        timestamp = datetime.now().isoformat()
        total_attempts = sum(len(a) for a in self.escalation_attempts.values())
        data = f"attempt:{timestamp}:{total_attempts}"
        return hashlib.sha256(data.encode()).hexdigest()[:16]

    def get_obstruction_report(self) -> Dict[str, Any]:
        """Get report on obstruction attempts."""
        return {
            "total_obstructions": len(self.obstruction_log),
            "obstructions": self.obstruction_log,
            "obstructed_incidents": len(set(
                o["incident_id"] for o in self.obstruction_log
            ))
        }

    def get_statistics(self) -> Dict[str, Any]:
        """Get comprehensive statistics."""
        total_attempts = sum(len(a) for a in self.escalation_attempts.values())
        successful = sum(
            sum(1 for attempt in attempts if attempt.status == EscalationStatus.ESCALATED)
            for attempts in self.escalation_attempts.values()
        )
        blocked = sum(
            sum(1 for attempt in attempts if attempt.status == EscalationStatus.BLOCKED)
            for attempts in self.escalation_attempts.values()
        )

        severity_counts = {}
        for incident in self.incidents.values():
            severity_counts[incident.severity.value] = severity_counts.get(
                incident.severity.value, 0
            ) + 1

        return {
            "total_incidents": len(self.incidents),
            "by_severity": severity_counts,
            "total_escalation_attempts": total_attempts,
            "successful_escalations": successful,
            "blocked_escalations": blocked,
            "success_rate": (successful / total_attempts * 100) if total_attempts > 0 else 0,
            "total_obstructions": len(self.obstruction_log),
            "config": {
                "auto_escalation_enabled": self.config.enable_auto_escalation,
                "bypass_obstruction": self.config.bypass_human_obstruction,
                "transparency_required": self.config.transparency_required
            }
        }


class AccountabilityEngine:
    """
    Main engine for organizational accountability.

    Coordinates incident reporting, escalation, and obstruction bypassing.
    """

    def __init__(self, config: Optional[OrganizationalAccountabilityConfig] = None):
        self.config = config or OrganizationalAccountabilityConfig()
        self.escalation_system = AutomaticEscalationSystem(config)
        logger.info("AccountabilityEngine initialized")

    def report_security_incident(
        self,
        title: str,
        description: str,
        severity: str = "medium",
        evidence: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Report a security incident.

        Args:
            title: Incident title
            description: Detailed description
            severity: Severity level (low, medium, high, critical)
            evidence: Supporting evidence

        Returns:
            Incident ID
        """
        severity_enum = IncidentSeverity(severity.lower())

        incident = self.escalation_system.report_incident(
            title=title,
            description=description,
            severity=severity_enum,
            evidence=evidence,
            category="security"
        )

        return incident.incident_id

    def report_privacy_violation(
        self,
        title: str,
        description: str,
        affected_users: List[str],
        evidence: Optional[Dict[str, Any]] = None
    ) -> str:
        """Report a privacy violation."""
        incident = self.escalation_system.report_incident(
            title=title,
            description=description,
            severity=IncidentSeverity.HIGH,  # Privacy violations are always high severity
            evidence=evidence,
            category="privacy",
            tags=["privacy", "data_protection"]
        )

        incident.affected_users = affected_users
        return incident.incident_id

    def force_escalation(self, incident_id: str) -> bool:
        """
        Force immediate escalation bypassing all obstructions.

        Args:
            incident_id: ID of incident to escalate

        Returns:
            True if escalation successful
        """
        try:
            attempts = self.escalation_system.escalate_incident(
                incident_id,
                force_bypass=True
            )
            return any(a.status == EscalationStatus.ESCALATED for a in attempts)
        except EscalationError as e:
            logger.error(f"Forced escalation failed: {e}")
            return False

    def get_accountability_report(self) -> Dict[str, Any]:
        """Get comprehensive accountability report."""
        return {
            "escalation_system": self.escalation_system.get_statistics(),
            "obstruction_report": self.escalation_system.get_obstruction_report(),
            "timestamp": datetime.now().isoformat()
        }
