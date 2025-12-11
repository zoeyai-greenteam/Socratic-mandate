"""
Full Integration Example for Socratic Mandate Framework

This demonstrates all five pillars working together to protect users
and ensure accountability in an AI system.
"""

from datetime import datetime
from typing import Dict, Any, Optional

from socratic_mandate.core.config import Config
from socratic_mandate.pillars.cognitive_resilience import CognitiveResilienceEngine
from socratic_mandate.pillars.consent_gateway import (
    TieredConsentGateway,
    RiskCategory,
    ConsentLevel
)
from socratic_mandate.pillars.zero_trust_data import DataExclusivityEngine
from socratic_mandate.pillars.organizational_accountability import (
    AccountabilityEngine,
    IncidentSeverity
)


class SocraticMandateAIWrapper:
    """
    AI System Wrapper implementing all 5 pillars of Socratic Mandate.

    This class demonstrates how to integrate all pillars into a production AI system.
    """

    def __init__(self, config: Optional[Config] = None):
        """Initialize with all pillar engines."""
        self.config = config or Config()

        # Initialize all pillars
        self.cognitive_engine = CognitiveResilienceEngine(
            self.config.cognitive_resilience
        )
        self.consent_gateway = TieredConsentGateway(
            self.config.consent_gateway
        )
        self.data_exclusivity = DataExclusivityEngine(
            self.config.zero_trust_data,
            log_file="socratic_mandate_compliance.log"
        )
        self.accountability = AccountabilityEngine(
            self.config.organizational_accountability
        )

        print("✓ Socratic Mandate AI Wrapper Initialized")
        print("  - Cognitive Resilience: Active")
        print("  - Consent Gateway: Active")
        print("  - Zero-Trust Data: Active")
        print("  - Organizational Accountability: Active")

    def process_query(
        self,
        user_id: str,
        query: str,
        ai_response: str,
        confidence: Optional[float] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process a user query through all 5 pillars.

        Args:
            user_id: Unique user identifier
            query: User's input query
            ai_response: Raw AI-generated response
            confidence: AI confidence score
            metadata: Additional context

        Returns:
            Dictionary with processed response and compliance information
        """
        print(f"\n{'='*60}")
        print(f"Processing Query for User: {user_id}")
        print(f"{'='*60}")

        result = {
            "user_id": user_id,
            "timestamp": datetime.now().isoformat(),
            "original_query": query,
            "violations": [],
            "consent_status": {},
            "compliance": {}
        }

        # PILLAR IV: Input Layer Firewall (First Line of Defense)
        print("\n[Pillar IV] Checking input through firewall...")
        input_check = self.data_exclusivity.process_input(
            data=query,
            user_id=user_id,
            metadata=metadata
        )

        if not input_check['allowed']:
            print("⚠️  FIREWALL VIOLATION: Input contains unauthorized data")
            result['violations'].extend(input_check['violations'])

            # Report to accountability system
            self.accountability.report_security_incident(
                title="Input Firewall Violation",
                description="User input contained unauthorized data",
                severity="medium",
                evidence={"violations": input_check['violations']}
            )

            result['allowed'] = False
            result['sanitized_query'] = input_check['sanitized_data']
            return result

        result['sanitized_query'] = input_check['sanitized_data']
        print("✓ Input cleared firewall")

        # PILLAR III: Consent Gateway (Check if user has consent for this operation)
        print("\n[Pillar III] Verifying consent...")

        # Determine risk category from query
        risk_category, required_level = self._categorize_query(query)

        consent_request = self.consent_gateway.request_consent(
            user_id=user_id,
            template_name=self._get_template_name(risk_category),
            metadata={"query_category": risk_category.value}
        )

        result['consent_status'] = consent_request

        if consent_request['consent_required']:
            print(f"⚠️  CONSENT REQUIRED: {required_level.value} level for {risk_category.value}")
            result['consent_required'] = True
            result['consent_details'] = consent_request
            return result

        print(f"✓ Valid consent exists for {risk_category.value}")

        # PILLAR I & II: Cognitive Resilience (Process AI response)
        print("\n[Pillars I & II] Processing response through cognitive resilience...")

        cognitive_result = self.cognitive_engine.process_response(
            query=query,
            response=ai_response,
            confidence_score=confidence,
            context=metadata
        )

        result['processed_response'] = cognitive_result['processed_response']
        result['epistemic_state'] = {
            'confidence': cognitive_result['epistemic_state'].confidence,
            'uncertainty_level': cognitive_result['epistemic_state'].uncertainty_level.value,
            'external_validation_needed': cognitive_result['epistemic_state'].external_validation_needed
        }
        result['friction_applied'] = cognitive_result['friction_applied']

        if cognitive_result['friction_applied']:
            print(f"⚠️  FRICTION APPLIED: {cognitive_result['friction_trigger']}")
        else:
            print("✓ No friction required")

        # PILLAR IV: Output Compliance Logging
        print("\n[Pillar IV] Logging to immutable compliance log...")
        self.data_exclusivity.compliance_log.add_entry(
            entry_type="data_access" if result.get('allowed', True) else "firewall_block",
            user_id=user_id,
            action="query_processed",
            data=query + ai_response,
            result="success",
            metadata={
                "consent_verified": not consent_request['consent_required'],
                "friction_applied": cognitive_result['friction_applied'],
                "violations": len(input_check['violations'])
            }
        )
        print("✓ Logged to immutable compliance chain")

        # PILLAR V: Automatic reporting if violations detected
        if result['violations']:
            print("\n[Pillar V] Violations detected - automatic reporting...")
            incident_id = self.accountability.report_security_incident(
                title="Data Exclusivity Violation",
                description=f"User query contained {len(result['violations'])} violations",
                severity="medium",
                evidence={
                    "user_id": user_id,
                    "violations": result['violations'],
                    "timestamp": result['timestamp']
                }
            )
            result['incident_id'] = incident_id
            print(f"✓ Incident reported: {incident_id}")

        result['allowed'] = True
        result['compliance']['firewall_passed'] = True
        result['compliance']['consent_verified'] = True
        result['compliance']['logged'] = True

        return result

    def _categorize_query(self, query: str) -> tuple:
        """Categorize query to determine risk level and consent requirements."""
        query_lower = query.lower()

        # Medical
        if any(word in query_lower for word in ['medical', 'diagnosis', 'treatment', 'medication', 'health', 'symptom']):
            return RiskCategory.MEDICAL, ConsentLevel.CRITICAL

        # Financial
        if any(word in query_lower for word in ['invest', 'stock', 'financial', 'money', 'trading', 'portfolio']):
            return RiskCategory.FINANCIAL, ConsentLevel.CRITICAL

        # Legal
        if any(word in query_lower for word in ['legal', 'law', 'lawsuit', 'contract', 'attorney']):
            return RiskCategory.LEGAL, ConsentLevel.CRITICAL

        # Personal Data
        if any(word in query_lower for word in ['personal', 'private', 'data', 'information']):
            return RiskCategory.PERSONAL_DATA, ConsentLevel.ELEVATED

        # Default
        return RiskCategory.GENERAL, ConsentLevel.BASIC

    def _get_template_name(self, risk_category: RiskCategory) -> str:
        """Map risk category to consent template name."""
        mapping = {
            RiskCategory.MEDICAL: "medical_advice",
            RiskCategory.FINANCIAL: "financial_advice",
            RiskCategory.LEGAL: "legal_advice",
            RiskCategory.PERSONAL_DATA: "personal_data",
            RiskCategory.GENERAL: "general_usage"
        }
        return mapping.get(risk_category, "general_usage")

    def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status across all pillars."""
        return {
            "cognitive_resilience": self.cognitive_engine.get_metrics(),
            "consent_gateway": self.consent_gateway.get_statistics(),
            "data_exclusivity": self.data_exclusivity.get_comprehensive_statistics(),
            "accountability": self.accountability.get_accountability_report(),
            "timestamp": datetime.now().isoformat()
        }


def demo_scenario_1_safe_query():
    """Scenario 1: Safe, general query - should pass all checks."""
    print("\n" + "=" * 70)
    print("SCENARIO 1: Safe General Query")
    print("=" * 70)

    ai_system = SocraticMandateAIWrapper()

    # Grant general usage consent first
    ai_system.consent_gateway.grant_consent(
        user_id="alice",
        template_name="general_usage",
        acknowledgments_accepted=["I understand that AI systems may make mistakes",
                                  "I agree to use AI assistance responsibly"],
        liability_accepted=True
    )

    result = ai_system.process_query(
        user_id="alice",
        query="What is the capital of France?",
        ai_response="The capital of France is Paris.",
        confidence=0.95
    )

    print(f"\n{'='*60}")
    print("RESULT:")
    print(f"{'='*60}")
    print(f"Allowed: {result.get('allowed', False)}")
    print(f"Violations: {len(result.get('violations', []))}")
    print(f"Friction Applied: {result.get('friction_applied', False)}")


def demo_scenario_2_medical_query():
    """Scenario 2: Medical query without consent - should require consent."""
    print("\n" + "=" * 70)
    print("SCENARIO 2: Medical Query Without Consent")
    print("=" * 70)

    ai_system = SocraticMandateAIWrapper()

    result = ai_system.process_query(
        user_id="bob",
        query="Should I take aspirin for my headache?",
        ai_response="Aspirin can help with headaches, but consult a doctor.",
        confidence=0.6
    )

    print(f"\n{'='*60}")
    print("RESULT:")
    print(f"{'='*60}")
    print(f"Consent Required: {result.get('consent_required', False)}")
    if result.get('consent_required'):
        print(f"Risk Category: {result['consent_details']['risk_category']}")
        print(f"Required Level: {result['consent_details']['required_level']}")


def demo_scenario_3_pii_violation():
    """Scenario 3: Query with PII - should trigger firewall."""
    print("\n" + "=" * 70)
    print("SCENARIO 3: Query with PII (Firewall Test)")
    print("=" * 70)

    ai_system = SocraticMandateAIWrapper()

    result = ai_system.process_query(
        user_id="charlie",
        query="My email is charlie@example.com and I need help with my account",
        ai_response="I can help with your account.",
        confidence=0.9
    )

    print(f"\n{'='*60}")
    print("RESULT:")
    print(f"{'='*60}")
    print(f"Allowed: {result.get('allowed', False)}")
    print(f"Violations: {len(result.get('violations', []))}")
    if result.get('violations'):
        print("Violation Details:")
        for v in result['violations']:
            print(f"  - {v['violation_type']}: {v['description']}")


def demo_scenario_4_full_workflow():
    """Scenario 4: Complete workflow with consent grant."""
    print("\n" + "=" * 70)
    print("SCENARIO 4: Complete Workflow with Consent")
    print("=" * 70)

    ai_system = SocraticMandateAIWrapper()

    # Step 1: Try medical query without consent
    print("\n--- Step 1: Medical query without consent ---")
    result1 = ai_system.process_query(
        user_id="diana",
        query="What medication should I take for high blood pressure?",
        ai_response="Common medications include ACE inhibitors, but consult your doctor.",
        confidence=0.7
    )

    if result1.get('consent_required'):
        print("✓ Consent required as expected")

        # Step 2: Grant consent
        print("\n--- Step 2: Granting medical consent ---")
        consent_details = result1['consent_details']
        ai_system.consent_gateway.grant_consent(
            user_id="diana",
            template_name="medical_advice",
            acknowledgments_accepted=consent_details['acknowledgments'],
            liability_accepted=True,
            signature="diana_signature_hash"
        )
        print("✓ Consent granted")

        # Step 3: Retry query with valid consent
        print("\n--- Step 3: Retrying query with valid consent ---")
        result2 = ai_system.process_query(
            user_id="diana",
            query="What medication should I take for high blood pressure?",
            ai_response="Common medications include ACE inhibitors, but consult your doctor.",
            confidence=0.7
        )

        print(f"\n{'='*60}")
        print("FINAL RESULT:")
        print(f"{'='*60}")
        print(f"Allowed: {result2.get('allowed', False)}")
        print(f"Friction Applied: {result2.get('friction_applied', False)}")
        print(f"Response processed through all 5 pillars successfully!")


def main():
    """Run all demonstration scenarios."""
    print("\n" + "=" * 70)
    print("SOCRATIC MANDATE FRAMEWORK - FULL INTEGRATION DEMO")
    print("=" * 70)

    demo_scenario_1_safe_query()
    demo_scenario_2_medical_query()
    demo_scenario_3_pii_violation()
    demo_scenario_4_full_workflow()

    print("\n" + "=" * 70)
    print("ALL SCENARIOS COMPLETED")
    print("=" * 70)
    print("\nThe Socratic Mandate Framework successfully:")
    print("  ✓ Protected users from automation bias (Pillars I & II)")
    print("  ✓ Enforced tiered consent (Pillar III)")
    print("  ✓ Blocked unauthorized data (Pillar IV)")
    print("  ✓ Maintained immutable audit logs (Pillar IV)")
    print("  ✓ Reported incidents automatically (Pillar V)")


if __name__ == "__main__":
    main()
