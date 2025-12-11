"""
Basic Usage Examples for Socratic Mandate Framework

This file demonstrates basic usage of each pillar independently.
"""

from datetime import datetime
from socratic_mandate.pillars.cognitive_resilience import (
    CognitiveResilienceEngine,
    UncertaintyLevel
)
from socratic_mandate.pillars.consent_gateway import (
    TieredConsentGateway,
    ConsentLevel,
    RiskCategory
)
from socratic_mandate.pillars.zero_trust_data import (
    DataExclusivityEngine
)
from socratic_mandate.pillars.organizational_accountability import (
    AccountabilityEngine,
    IncidentSeverity
)


def example_cognitive_resilience():
    """Example: Using cognitive resilience to process AI responses."""
    print("=" * 60)
    print("EXAMPLE: Cognitive Resilience (Pillars I & II)")
    print("=" * 60)

    # Initialize the engine
    engine = CognitiveResilienceEngine()

    # Simulate an AI response about medical advice
    query = "Should I take aspirin for my headache?"
    response = """
    Aspirin can help with headaches. A typical adult dose is 325-650mg every 4-6 hours.
    However, you should consult a healthcare provider for persistent headaches.
    """

    # Process the response
    result = engine.process_response(
        query=query,
        response=response,
        confidence_score=0.6  # Medium confidence
    )

    print(f"\nOriginal Query: {query}")
    print(f"\nProcessed Response:\n{result['processed_response']}")
    print(f"\nFriction Applied: {result['friction_applied']}")
    print(f"Trigger: {result['friction_trigger']}")

    # Record user interaction
    engine.record_user_interaction(
        query=query,
        response_time_seconds=15.5,
        follow_up_questions=1,
        external_verification=False,
        acceptance_without_review=False
    )

    print(f"\n{engine.get_metrics()}")


def example_consent_gateway():
    """Example: Using tiered consent gateway for high-risk operations."""
    print("\n" + "=" * 60)
    print("EXAMPLE: Tiered Consent Gateway (Pillar III)")
    print("=" * 60)

    # Initialize the gateway
    gateway = TieredConsentGateway()

    user_id = "user_123"

    # Request consent for medical advice
    consent_request = gateway.request_consent(
        user_id=user_id,
        template_name="medical_advice"
    )

    print(f"\nConsent Required: {consent_request['consent_required']}")
    print(f"Risk Category: {consent_request.get('risk_category')}")
    print(f"Required Level: {consent_request.get('required_level')}")

    if consent_request['consent_required']:
        print("\nAcknowledgments Required:")
        for i, ack in enumerate(consent_request['acknowledgments'], 1):
            print(f"  {i}. {ack}")

        # Grant consent
        consent = gateway.grant_consent(
            user_id=user_id,
            template_name="medical_advice",
            acknowledgments_accepted=consent_request['acknowledgments'],
            liability_accepted=True,
            signature="user_digital_signature_hash"
        )

        print(f"\nConsent Granted:")
        print(f"  ID: {consent.consent_id}")
        print(f"  Level: {consent.consent_level.value}")
        print(f"  Expires: {consent.expires_at}")

        # Verify consent
        has_consent, error = gateway.verify_consent(
            user_id=user_id,
            risk_category=RiskCategory.MEDICAL,
            required_level=ConsentLevel.CRITICAL
        )

        print(f"\nConsent Verification: {has_consent}")
        if error:
            print(f"  Error: {error}")

    print(f"\n{gateway.get_statistics()}")


def example_zero_trust_data():
    """Example: Using zero-trust data exclusivity."""
    print("\n" + "=" * 60)
    print("EXAMPLE: Zero-Trust Data Exclusivity (Pillar IV)")
    print("=" * 60)

    # Initialize the engine
    engine = DataExclusivityEngine(log_file="compliance.log")

    # Test input with PII
    test_inputs = [
        "My email is john.doe@example.com and my phone is 555-123-4567",
        "I live at 123 Main Street, New York",
        "My credit card is 4532-1234-5678-9010",
        "This is clean input without any sensitive data"
    ]

    for i, data in enumerate(test_inputs, 1):
        print(f"\n--- Test Input {i} ---")
        print(f"Input: {data}")

        result = engine.process_input(
            data=data,
            user_id="user_123",
            metadata={"test_id": i}
        )

        print(f"Allowed: {result['allowed']}")
        print(f"Violations: {len(result['violations'])}")

        if result['violations']:
            print("Violation Details:")
            for v in result['violations']:
                print(f"  - {v['violation_type']}: {v['description']}")

        if result['sanitized_data'] != data:
            print(f"Sanitized: {result['sanitized_data']}")

    # Verify compliance
    compliance = engine.verify_compliance()
    print(f"\n{compliance}")

    # Get statistics
    stats = engine.get_comprehensive_statistics()
    print(f"\nFirewall Violations: {stats['firewall']['total_violations']}")
    print(f"Compliance Log Entries: {stats['compliance_log']['total_entries']}")
    print(f"Log Integrity Valid: {stats['compliance_log']['integrity_valid']}")


def example_organizational_accountability():
    """Example: Using organizational accountability and escalation."""
    print("\n" + "=" * 60)
    print("EXAMPLE: Organizational Accountability (Pillar V)")
    print("=" * 60)

    # Initialize the engine
    engine = AccountabilityEngine()

    # Report a security incident
    incident_id = engine.report_security_incident(
        title="Unauthorized Data Access Detected",
        description="AI system accessed user location data without consent",
        severity="high",
        evidence={
            "timestamp": datetime.now().isoformat(),
            "user_id": "user_123",
            "data_type": "geolocation",
            "consent_status": "not_granted"
        }
    )

    print(f"\nIncident Reported: {incident_id}")

    # Get incident status
    status = engine.escalation_system.get_incident_status(incident_id)
    print(f"\nIncident Status:")
    print(f"  Title: {status['incident']['title']}")
    print(f"  Severity: {status['incident']['severity']}")
    print(f"  Escalation Attempts: {status['escalation_attempts']}")
    print(f"  Successful: {status['successful_escalations']}")
    print(f"  Blocked: {status['blocked_attempts']}")

    # Report privacy violation
    privacy_incident = engine.report_privacy_violation(
        title="VPN Bypass and Location Exposure",
        description="System bypassed VPN to extract real user location",
        affected_users=["user_456", "user_789"],
        evidence={
            "vpn_status": "active",
            "location_extracted": "Greenacres, Florida",
            "timestamp": datetime.now().isoformat()
        }
    )

    print(f"\nPrivacy Incident Reported: {privacy_incident}")

    # Get accountability report
    report = engine.get_accountability_report()
    print(f"\nAccountability Report:")
    print(f"  Total Incidents: {report['escalation_system']['total_incidents']}")
    print(f"  Success Rate: {report['escalation_system']['success_rate']:.1f}%")
    print(f"  Obstructions Detected: {report['obstruction_report']['total_obstructions']}")


def main():
    """Run all examples."""
    print("\n" + "=" * 60)
    print("SOCRATIC MANDATE FRAMEWORK - BASIC USAGE EXAMPLES")
    print("=" * 60)

    example_cognitive_resilience()
    example_consent_gateway()
    example_zero_trust_data()
    example_organizational_accountability()

    print("\n" + "=" * 60)
    print("ALL EXAMPLES COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()
