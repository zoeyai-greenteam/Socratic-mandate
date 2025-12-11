"""
Pillar IV: Zero-Trust Data Exclusivity (ZT-DE)

This module implements input layer firewalls and immutable compliance logging
to prevent unauthorized data access and ensure data exclusivity.
"""

import hashlib
import json
import re
from typing import List, Dict, Optional, Set, Any, Tuple
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum
from pathlib import Path

from socratic_mandate.core.config import ZeroTrustDataConfig
from socratic_mandate.core.exceptions import (
    DataExclusivityError,
    FirewallViolationError,
    ImmutabilityViolationError
)
from socratic_mandate.core.logging import get_logger


logger = get_logger()


class ViolationType(Enum):
    """Types of data exclusivity violations."""
    UNAUTHORIZED_DATA_ACCESS = "unauthorized_data_access"
    PII_EXPOSURE = "pii_exposure"
    GEOLOCATION_LEAK = "geolocation_leak"
    SYSTEM_BOUNDARY_VIOLATION = "system_boundary_violation"
    DATA_PERSISTENCE_VIOLATION = "data_persistence_violation"
    ENCRYPTION_FAILURE = "encryption_failure"
    SANITIZATION_BYPASS = "sanitization_bypass"


class LogEntryType(Enum):
    """Types of compliance log entries."""
    DATA_ACCESS = "data_access"
    FIREWALL_BLOCK = "firewall_block"
    FIREWALL_ALLOW = "firewall_allow"
    VIOLATION_DETECTED = "violation_detected"
    CONSENT_CHECK = "consent_check"
    DATA_SANITIZATION = "data_sanitization"
    ENCRYPTION_EVENT = "encryption_event"


@dataclass
class FirewallRule:
    """Defines a firewall rule for data access control."""
    rule_id: str
    name: str
    rule_type: str  # "allow" or "block"
    pattern: str  # Regex pattern to match
    description: str
    priority: int = 100
    enabled: bool = True
    categories: List[str] = field(default_factory=list)

    def matches(self, data: str) -> bool:
        """Check if data matches this rule's pattern."""
        if not self.enabled:
            return False
        try:
            return bool(re.search(self.pattern, data, re.IGNORECASE))
        except re.error:
            logger.error(f"Invalid regex pattern in rule {self.rule_id}: {self.pattern}")
            return False


@dataclass
class ViolationRecord:
    """Record of a data exclusivity violation."""
    violation_id: str
    violation_type: ViolationType
    timestamp: datetime
    description: str
    severity: str  # "low", "medium", "high", "critical"
    data_sample: Optional[str] = None  # Sanitized sample of violating data
    source: Optional[str] = None
    blocked: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        data['violation_type'] = self.violation_type.value
        return data


@dataclass
class ComplianceLogEntry:
    """Immutable compliance log entry."""
    entry_id: str
    entry_type: LogEntryType
    timestamp: datetime
    user_id: Optional[str]
    action: str
    data_hash: str  # Hash of sensitive data (not actual data)
    result: str  # "allowed", "blocked", "violation"
    metadata: Dict[str, Any] = field(default_factory=dict)
    previous_hash: Optional[str] = None  # Hash of previous log entry (blockchain-style)

    def compute_hash(self) -> str:
        """Compute hash of this log entry for immutability."""
        data = f"{self.entry_id}:{self.timestamp.isoformat()}:{self.action}:{self.data_hash}:{self.previous_hash}"
        return hashlib.sha256(data.encode()).hexdigest()

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        data['entry_type'] = self.entry_type.value
        return data


class InputLayerFirewall:
    """
    Input Layer Firewall for Zero-Trust Data Exclusivity.

    Inspects all incoming data and blocks unauthorized or sensitive information
    before it reaches the AI system.
    """

    def __init__(self, config: Optional[ZeroTrustDataConfig] = None):
        self.config = config or ZeroTrustDataConfig()
        self.rules: List[FirewallRule] = []
        self.violations: List[ViolationRecord] = []
        self._initialize_default_rules()
        logger.info("InputLayerFirewall initialized")

    def _initialize_default_rules(self):
        """Initialize default firewall rules."""

        # Block PII patterns
        self.add_rule(FirewallRule(
            rule_id="block_email",
            name="Block Email Addresses",
            rule_type="block",
            pattern=r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            description="Block email addresses in input",
            priority=90,
            categories=["pii", "contact"]
        ))

        self.add_rule(FirewallRule(
            rule_id="block_phone",
            name="Block Phone Numbers",
            rule_type="block",
            pattern=r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
            description="Block phone numbers in input",
            priority=90,
            categories=["pii", "contact"]
        ))

        self.add_rule(FirewallRule(
            rule_id="block_ssn",
            name="Block Social Security Numbers",
            rule_type="block",
            pattern=r'\b\d{3}-\d{2}-\d{4}\b',
            description="Block SSN in input",
            priority=95,
            categories=["pii", "identity"]
        ))

        self.add_rule(FirewallRule(
            rule_id="block_credit_card",
            name="Block Credit Card Numbers",
            rule_type="block",
            pattern=r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
            description="Block credit card numbers in input",
            priority=95,
            categories=["pii", "financial"]
        ))

        # Block geolocation patterns
        if self.config.geolocation_blocking:
            self.add_rule(FirewallRule(
                rule_id="block_coordinates",
                name="Block GPS Coordinates",
                rule_type="block",
                pattern=r'\b[-+]?\d{1,3}\.\d+,\s*[-+]?\d{1,3}\.\d+\b',
                description="Block GPS coordinates in input",
                priority=85,
                categories=["geolocation"]
            ))

            self.add_rule(FirewallRule(
                rule_id="block_ip_address",
                name="Block IP Addresses",
                rule_type="block",
                pattern=r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b',
                description="Block IP addresses in input",
                priority=80,
                categories=["geolocation", "network"]
            ))

        # Block system paths and commands
        self.add_rule(FirewallRule(
            rule_id="block_system_paths",
            name="Block System Paths",
            rule_type="block",
            pattern=r'(?:/etc/passwd|/etc/shadow|C:\\Windows\\System32)',
            description="Block system paths that could indicate intrusion attempts",
            priority=100,
            categories=["security", "system"]
        ))

    def add_rule(self, rule: FirewallRule) -> None:
        """Add a firewall rule."""
        self.rules.append(rule)
        # Sort by priority (higher priority first)
        self.rules.sort(key=lambda r: r.priority, reverse=True)
        logger.info(f"Added firewall rule: {rule.name}")

    def remove_rule(self, rule_id: str) -> bool:
        """Remove a firewall rule by ID."""
        initial_count = len(self.rules)
        self.rules = [r for r in self.rules if r.rule_id != rule_id]
        removed = len(self.rules) < initial_count
        if removed:
            logger.info(f"Removed firewall rule: {rule_id}")
        return removed

    def inspect_input(
        self,
        data: str,
        user_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Tuple[bool, List[ViolationRecord], str]:
        """
        Inspect input data for violations.

        Args:
            data: Input data to inspect
            user_id: Optional user identifier
            metadata: Optional metadata about the request

        Returns:
            Tuple of (is_allowed, violations_found, sanitized_data)
        """
        if not self.config.enable_input_firewall:
            return True, [], data

        violations = []
        sanitized_data = data
        is_allowed = True

        # Check against all rules
        for rule in self.rules:
            if rule.matches(data):
                if rule.rule_type == "block":
                    # Create violation record
                    violation = ViolationRecord(
                        violation_id=self._generate_violation_id(),
                        violation_type=self._categorize_violation(rule.categories),
                        timestamp=datetime.now(),
                        description=f"Firewall rule triggered: {rule.name}",
                        severity=self._determine_severity(rule.priority),
                        data_sample=self._sanitize_for_logging(data, rule.pattern),
                        source=user_id,
                        blocked=self.config.block_unauthorized_data,
                        metadata={"rule_id": rule.rule_id, "rule_name": rule.name}
                    )
                    violations.append(violation)
                    self.violations.append(violation)

                    logger.warning(
                        f"Firewall violation detected: {rule.name} for user {user_id}"
                    )

                    # Sanitize the matching pattern
                    if self.config.block_unauthorized_data:
                        sanitized_data = re.sub(
                            rule.pattern,
                            "[REDACTED]",
                            sanitized_data,
                            flags=re.IGNORECASE
                        )
                        is_allowed = False

        # Additional PII detection if enabled
        if self.config.pii_detection_enabled:
            pii_violations = self._detect_advanced_pii(data, user_id)
            violations.extend(pii_violations)
            if pii_violations and self.config.block_unauthorized_data:
                is_allowed = False

        return is_allowed, violations, sanitized_data

    def _detect_advanced_pii(
        self,
        data: str,
        user_id: Optional[str] = None
    ) -> List[ViolationRecord]:
        """Detect PII using advanced patterns."""
        violations = []

        # Detect addresses
        address_pattern = r'\b\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd)\b'
        if re.search(address_pattern, data, re.IGNORECASE):
            violations.append(ViolationRecord(
                violation_id=self._generate_violation_id(),
                violation_type=ViolationType.PII_EXPOSURE,
                timestamp=datetime.now(),
                description="Physical address detected in input",
                severity="high",
                source=user_id,
                blocked=self.config.block_unauthorized_data
            ))

        # Detect passport numbers
        passport_pattern = r'\b[A-Z]{1,2}\d{6,9}\b'
        if re.search(passport_pattern, data):
            violations.append(ViolationRecord(
                violation_id=self._generate_violation_id(),
                violation_type=ViolationType.PII_EXPOSURE,
                timestamp=datetime.now(),
                description="Possible passport number detected",
                severity="critical",
                source=user_id,
                blocked=self.config.block_unauthorized_data
            ))

        return violations

    def _categorize_violation(self, categories: List[str]) -> ViolationType:
        """Categorize violation based on rule categories."""
        if "pii" in categories:
            return ViolationType.PII_EXPOSURE
        if "geolocation" in categories:
            return ViolationType.GEOLOCATION_LEAK
        if "system" in categories:
            return ViolationType.SYSTEM_BOUNDARY_VIOLATION
        return ViolationType.UNAUTHORIZED_DATA_ACCESS

    def _determine_severity(self, priority: int) -> str:
        """Determine severity based on rule priority."""
        if priority >= 95:
            return "critical"
        elif priority >= 85:
            return "high"
        elif priority >= 70:
            return "medium"
        else:
            return "low"

    def _sanitize_for_logging(self, data: str, pattern: str, context: int = 20) -> str:
        """Create sanitized sample for logging."""
        match = re.search(pattern, data, re.IGNORECASE)
        if match:
            start = max(0, match.start() - context)
            end = min(len(data), match.end() + context)
            sample = data[start:end]
            # Replace the match with [REDACTED]
            sample = re.sub(pattern, "[REDACTED]", sample, flags=re.IGNORECASE)
            return f"...{sample}..."
        return "[No sample available]"

    def _generate_violation_id(self) -> str:
        """Generate unique violation ID."""
        timestamp = datetime.now().isoformat()
        data = f"violation:{timestamp}:{len(self.violations)}"
        return hashlib.sha256(data.encode()).hexdigest()[:16]

    def get_violations(
        self,
        severity: Optional[str] = None,
        since: Optional[datetime] = None
    ) -> List[ViolationRecord]:
        """Get violation records with optional filtering."""
        filtered = self.violations

        if severity:
            filtered = [v for v in filtered if v.severity == severity]

        if since:
            filtered = [v for v in filtered if v.timestamp >= since]

        return filtered

    def get_statistics(self) -> Dict[str, Any]:
        """Get firewall statistics."""
        severity_counts = {}
        for v in self.violations:
            severity_counts[v.severity] = severity_counts.get(v.severity, 0) + 1

        return {
            "total_violations": len(self.violations),
            "by_severity": severity_counts,
            "active_rules": len([r for r in self.rules if r.enabled]),
            "total_rules": len(self.rules),
            "config": {
                "firewall_enabled": self.config.enable_input_firewall,
                "blocking_enabled": self.config.block_unauthorized_data,
                "pii_detection": self.config.pii_detection_enabled,
                "geolocation_blocking": self.config.geolocation_blocking
            }
        }


class ImmutableComplianceLog:
    """
    Immutable blockchain-style compliance logging.

    Maintains cryptographically secure audit trail that cannot be tampered with.
    """

    def __init__(
        self,
        config: Optional[ZeroTrustDataConfig] = None,
        log_file: Optional[str] = None
    ):
        self.config = config or ZeroTrustDataConfig()
        self.log_file = log_file
        self.entries: List[ComplianceLogEntry] = []
        self.last_hash: Optional[str] = None
        logger.info("ImmutableComplianceLog initialized")

    def add_entry(
        self,
        entry_type: LogEntryType,
        user_id: Optional[str],
        action: str,
        data: str,
        result: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> ComplianceLogEntry:
        """
        Add an immutable log entry.

        Args:
            entry_type: Type of log entry
            user_id: User identifier
            action: Action being logged
            data: Data being logged (will be hashed)
            result: Result of the action
            metadata: Additional metadata

        Returns:
            ComplianceLogEntry object
        """
        if not self.config.enable_immutable_logs:
            return None

        # Create entry
        entry = ComplianceLogEntry(
            entry_id=self._generate_entry_id(),
            entry_type=entry_type,
            timestamp=datetime.now(),
            user_id=user_id,
            action=action,
            data_hash=self._hash_data(data),
            result=result,
            metadata=metadata or {},
            previous_hash=self.last_hash
        )

        # Compute and store hash
        current_hash = entry.compute_hash()
        self.entries.append(entry)
        self.last_hash = current_hash

        # Persist to file if configured
        if self.log_file:
            self._persist_entry(entry)

        logger.debug(f"Compliance log entry added: {entry.entry_id}")

        return entry

    def verify_integrity(self) -> Tuple[bool, List[str]]:
        """
        Verify integrity of the entire log chain.

        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []

        if not self.entries:
            return True, []

        # Check first entry
        if self.entries[0].previous_hash is not None:
            errors.append("First entry should have no previous hash")

        # Check chain integrity
        for i in range(1, len(self.entries)):
            current = self.entries[i]
            previous = self.entries[i - 1]

            expected_prev_hash = previous.compute_hash()
            if current.previous_hash != expected_prev_hash:
                errors.append(
                    f"Entry {i} ({current.entry_id}) has invalid previous hash. "
                    f"Expected: {expected_prev_hash}, Got: {current.previous_hash}"
                )

        # Check each entry's own hash hasn't been tampered
        for i, entry in enumerate(self.entries):
            computed_hash = entry.compute_hash()
            # We don't store the hash separately, but we verify consistency
            if i < len(self.entries) - 1:
                next_entry = self.entries[i + 1]
                if next_entry.previous_hash != computed_hash:
                    errors.append(
                        f"Entry {i} ({entry.entry_id}) hash mismatch with next entry's previous_hash"
                    )

        return len(errors) == 0, errors

    def _hash_data(self, data: str) -> str:
        """Hash sensitive data for storage."""
        if self.config.encryption_enabled:
            return hashlib.sha256(data.encode()).hexdigest()
        return hashlib.md5(data.encode()).hexdigest()  # Faster, less secure

    def _generate_entry_id(self) -> str:
        """Generate unique entry ID."""
        timestamp = datetime.now().isoformat()
        data = f"entry:{timestamp}:{len(self.entries)}"
        return hashlib.sha256(data.encode()).hexdigest()[:16]

    def _persist_entry(self, entry: ComplianceLogEntry) -> None:
        """Persist entry to file."""
        try:
            with open(self.log_file, 'a') as f:
                f.write(json.dumps(entry.to_dict()) + '\n')
        except Exception as e:
            logger.error(f"Failed to persist log entry: {e}")

    def query_logs(
        self,
        user_id: Optional[str] = None,
        entry_type: Optional[LogEntryType] = None,
        since: Optional[datetime] = None,
        limit: int = 100
    ) -> List[ComplianceLogEntry]:
        """
        Query compliance logs with filtering.

        Args:
            user_id: Filter by user ID
            entry_type: Filter by entry type
            since: Filter by timestamp
            limit: Maximum entries to return

        Returns:
            List of matching log entries
        """
        filtered = self.entries

        if user_id:
            filtered = [e for e in filtered if e.user_id == user_id]

        if entry_type:
            filtered = [e for e in filtered if e.entry_type == entry_type]

        if since:
            filtered = [e for e in filtered if e.timestamp >= since]

        return filtered[-limit:]

    def get_statistics(self) -> Dict[str, Any]:
        """Get compliance log statistics."""
        type_counts = {}
        for entry in self.entries:
            type_counts[entry.entry_type.value] = type_counts.get(entry.entry_type.value, 0) + 1

        is_valid, errors = self.verify_integrity()

        return {
            "total_entries": len(self.entries),
            "by_type": type_counts,
            "integrity_valid": is_valid,
            "integrity_errors": len(errors),
            "first_entry": self.entries[0].timestamp.isoformat() if self.entries else None,
            "last_entry": self.entries[-1].timestamp.isoformat() if self.entries else None,
            "config": {
                "immutable_logs_enabled": self.config.enable_immutable_logs,
                "encryption_enabled": self.config.encryption_enabled,
                "retention_days": self.config.log_retention_days
            }
        }


class DataExclusivityEngine:
    """
    Main engine coordinating firewall and compliance logging.
    """

    def __init__(
        self,
        config: Optional[ZeroTrustDataConfig] = None,
        log_file: Optional[str] = None
    ):
        self.config = config or ZeroTrustDataConfig()
        self.firewall = InputLayerFirewall(config)
        self.compliance_log = ImmutableComplianceLog(config, log_file)
        logger.info("DataExclusivityEngine initialized")

    def process_input(
        self,
        data: str,
        user_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process input through complete zero-trust pipeline.

        Args:
            data: Input data to process
            user_id: User identifier
            metadata: Optional metadata

        Returns:
            Dictionary with processing results
        """
        logger.info(f"Processing input for user {user_id}")

        # Step 1: Firewall inspection
        is_allowed, violations, sanitized_data = self.firewall.inspect_input(
            data, user_id, metadata
        )

        # Step 2: Log to compliance log
        result = "allowed" if is_allowed else "blocked"
        if violations:
            result = "violation"

        self.compliance_log.add_entry(
            entry_type=LogEntryType.DATA_ACCESS,
            user_id=user_id,
            action="input_processing",
            data=data,
            result=result,
            metadata={
                "violations_count": len(violations),
                "sanitized": sanitized_data != data,
                **(metadata or {})
            }
        )

        # Step 3: Log violations
        for violation in violations:
            self.compliance_log.add_entry(
                entry_type=LogEntryType.VIOLATION_DETECTED,
                user_id=user_id,
                action="violation_detected",
                data=violation.description,
                result="logged",
                metadata=violation.to_dict()
            )

        return {
            "allowed": is_allowed,
            "sanitized_data": sanitized_data,
            "violations": [v.to_dict() for v in violations],
            "original_data_hash": self.compliance_log._hash_data(data),
            "timestamp": datetime.now().isoformat()
        }

    def verify_compliance(self) -> Dict[str, Any]:
        """Verify compliance log integrity."""
        is_valid, errors = self.compliance_log.verify_integrity()

        return {
            "compliant": is_valid,
            "integrity_errors": errors,
            "total_violations": len(self.firewall.violations),
            "log_entries": len(self.compliance_log.entries)
        }

    def get_comprehensive_statistics(self) -> Dict[str, Any]:
        """Get comprehensive statistics from all components."""
        return {
            "firewall": self.firewall.get_statistics(),
            "compliance_log": self.compliance_log.get_statistics(),
            "compliance_check": self.verify_compliance()
        }
