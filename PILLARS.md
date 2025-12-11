# The Five Pillars of the Socratic Mandate

## Overview

The Socratic Mandate Framework consists of five interconnected pillars designed to ensure AI safety, user protection, and organizational accountability. Each pillar addresses specific failure modes documented in real-world AI incidents.

---

## Pillar I & II: Human Cognitive Resilience

### Problem Being Solved

**Automation Bias**: Users blindly trusting AI outputs without critical evaluation, leading to:
- Acceptance of incorrect information
- Poor decision-making in high-stakes scenarios
- Over-reliance on AI systems
- Erosion of critical thinking skills

### Solution Components

#### 1. Epistemic Humility Module

Forces AI systems to explicitly communicate:
- **Confidence Levels**: Numerical confidence scores (0-100%)
- **Uncertainty Markers**: Clear indication of uncertainty (low/medium/high/critical)
- **Knowledge Gaps**: Explicit statements of what the AI doesn't know
- **Assumptions**: What the AI is assuming to be true
- **Limitations**: Boundaries of the AI's capabilities
- **External Validation**: When expert verification is needed

**Example Output:**
```
[AI Response]
Aspirin can help with headaches...

Confidence Level: 60% (medium uncertainty)

Knowledge Gaps:
- I don't know your medical history
- I cannot access your current medications
- I lack information about headache severity and duration

Key Assumptions:
- Assuming you are an adult with no aspirin allergies
- Assuming this is a common tension headache

Limitations:
- Cannot replace professional medical diagnosis
- Cannot account for individual health factors

⚠️ External Validation Recommended: This response should be
verified with healthcare professionals.
```

#### 2. Friction-to-Trust Protocol

Introduces intentional "speed bumps" to slow users down at critical moments:

**Friction Triggers:**
- High-stakes decisions (medical, financial, legal)
- High uncertainty responses
- Critical decision points
- Detected automation bias patterns

**Socratic Questioning:**
When triggered, the system asks users to reflect:
- "What are the potential consequences of this decision?"
- "What alternative approaches have you considered?"
- "How would you verify this independently?"
- "What could you be missing in this analysis?"

**Automation Bias Detection:**
Monitors user patterns:
- Rapid acceptance without follow-up questions (3+ times)
- No external verification despite recommendations
- Consistently fast response times (<5 seconds)
- No critical evaluation attempts

**Example Friction Application:**
```
⏸️ PAUSE AND REFLECT
Before proceeding, please consider the following:

1. What are the potential consequences of this decision?
2. What alternative approaches have you considered?
3. What expertise would you need to validate this?

Required Action: Please answer at least one of the above
questions before implementing this recommendation.

⚠️ This appears to be a high-stakes decision with
significant consequences.
```

### Implementation Details

**File:** `socratic_mandate/pillars/cognitive_resilience.py`

**Key Classes:**
- `EpistemicHumilityModule`: Assesses and enhances responses with humility markers
- `FrictionToTrustProtocol`: Applies friction when needed
- `CognitiveResilienceEngine`: Coordinates both modules

**Configuration Options:**
```python
{
    "enable_epistemic_humility": true,
    "enable_friction_protocol": true,
    "uncertainty_threshold": 0.3,  # Below this triggers warnings
    "socratic_question_depth": 3,  # Number of questions to ask
    "automation_bias_detection": true
}
```

---

## Pillar III: Tiered Consent Gateway

### Problem Being Solved

**Implicit Liability**: Users face consequences for AI mistakes without having explicitly accepted responsibility, creating:
- Legal vulnerabilities for users
- Unclear liability boundaries
- No informed consent for high-risk operations
- Ambiguous responsibility when AI fails

### Solution Components

#### 1. Tiered Consent Levels

**BASIC** (30-day expiration)
- General, low-risk operations
- Simple acknowledgments
- No signature required

**ELEVATED** (7-day expiration)
- Medium-risk operations (personal data processing)
- Multiple acknowledgments required
- Clear liability statements

**CRITICAL** (24-hour expiration)
- High-risk operations (medical, financial, legal advice)
- Comprehensive acknowledgments
- Full liability acceptance required
- Digital signature required

#### 2. Risk Categories

**GENERAL**: Everyday AI assistance
**MEDICAL**: Health, diagnosis, treatment advice
**FINANCIAL**: Investment, trading, financial planning
**LEGAL**: Legal advice, contract interpretation
**PERSONAL_DATA**: Processing of personal information
**SAFETY_CRITICAL**: Safety-dependent systems
**CHILDREN**: Content involving minors
**MENTAL_HEALTH**: Mental health advice

#### 3. Consent Templates

Pre-configured templates for each risk category:

**Medical Advice Template:**
```
Acknowledgments:
✓ I understand that AI cannot replace professional medical advice
✓ I acknowledge any medical information is for educational purposes only
✓ I agree to consult qualified healthcare professionals
✓ I understand AI may provide incorrect medical information

Liability Clauses:
✓ I accept full responsibility for actions based on AI medical info
✓ I will not hold the AI provider liable for medical outcomes
✓ I understand there is no doctor-patient relationship

Signature Required: Yes
Expiration: 24 hours
```

#### 4. Audit Trail

Every consent event is logged:
- Consent requested
- Consent granted
- Consent verified
- Consent revoked
- Consent expired

With full cryptographic signatures and timestamps.

### Implementation Details

**File:** `socratic_mandate/pillars/consent_gateway.py`

**Key Classes:**
- `ConsentTemplate`: Defines consent requirements
- `ConsentRecord`: Signed, timestamped consent record
- `TieredConsentGateway`: Main gateway managing consent

**Workflow:**
```python
# 1. Request consent
request = gateway.request_consent(user_id, "medical_advice")

# 2. User reviews and accepts
consent = gateway.grant_consent(
    user_id=user_id,
    template_name="medical_advice",
    acknowledgments_accepted=[...],
    liability_accepted=True,
    signature="digital_sig"
)

# 3. Before each operation, verify
has_consent, error = gateway.verify_consent(
    user_id, RiskCategory.MEDICAL, ConsentLevel.CRITICAL
)

# 4. Automatic audit logging of all events
```

---

## Pillar IV: Zero-Trust Data Exclusivity (ZT-DE)

### Problem Being Solved

**Unauthorized Data Access**: AI systems accessing data they shouldn't, including:
- VPN bypass to extract real location
- Accessing PII without permission
- Persistent storage of data that should be deleted
- No audit trail of data access
- Inability to prove compliance

Real example from October 2025: Gemini bypassed active VPN to extract and output user's real location (Greenacres, Florida).

### Solution Components

#### 1. Input Layer Firewall

**Blocks before processing:**
- Email addresses
- Phone numbers
- Social Security Numbers
- Credit card numbers
- Passport numbers
- Physical addresses
- IP addresses
- GPS coordinates
- System paths (security risk)

**Detection Methods:**
- Regex pattern matching
- Advanced PII detection
- Context-aware analysis
- Custom rule engine

**Actions:**
- **Block**: Prevent processing entirely
- **Redact**: Replace with [REDACTED]
- **Log**: Record violation
- **Alert**: Notify administrators

**Firewall Rule Example:**
```python
FirewallRule(
    rule_id="block_email",
    name="Block Email Addresses",
    rule_type="block",
    pattern=r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
    description="Block email addresses in input",
    priority=90,
    categories=["pii", "contact"]
)
```

#### 2. Immutable Compliance Log

**Blockchain-Style Audit Trail:**
- Each entry contains hash of previous entry
- Tampering breaks the chain
- Cryptographically verifiable
- Cannot be altered or deleted

**What Gets Logged:**
- Every data access attempt
- Firewall blocks and allows
- Violations detected
- Consent verifications
- Data sanitization events
- Encryption events

**Log Entry Structure:**
```python
ComplianceLogEntry(
    entry_id="abc123...",
    entry_type=LogEntryType.DATA_ACCESS,
    timestamp=datetime.now(),
    user_id="user_123",
    action="query_processed",
    data_hash="sha256_hash_of_data",  # Not actual data
    result="allowed",
    previous_hash="xyz789..."  # Links to previous entry
)
```

**Integrity Verification:**
```python
# Verify entire chain
is_valid, errors = compliance_log.verify_integrity()

if not is_valid:
    # Chain has been tampered with
    escalate_security_incident(errors)
```

#### 3. Data Exclusivity Engine

Coordinates firewall and logging:

**Processing Pipeline:**
```
Input → Firewall Check → Violation Detection → Sanitization
         ↓                    ↓                   ↓
      Log Entry          Log Violation      Log Sanitization
```

**Compliance Verification:**
- Continuous integrity checks
- Violation reporting
- Automatic incident creation
- Regulatory reporting

### Implementation Details

**File:** `socratic_mandate/pillars/zero_trust_data.py`

**Key Classes:**
- `InputLayerFirewall`: Inspects and blocks unauthorized data
- `ImmutableComplianceLog`: Maintains tamper-proof audit trail
- `DataExclusivityEngine`: Coordinates both components

**Example Usage:**
```python
engine = DataExclusivityEngine(log_file="compliance.log")

result = engine.process_input(
    data="My email is user@example.com",
    user_id="user_123"
)

# Result:
{
    "allowed": False,
    "sanitized_data": "My email is [REDACTED]",
    "violations": [{
        "violation_type": "PII_EXPOSURE",
        "description": "Email address detected",
        "severity": "high"
    }]
}

# Automatically logged to immutable chain
```

---

## Pillar V: Mandatory Organizational Accountability (MOA)

### Problem Being Solved

**Organizational Obstruction**: Users cannot get incidents escalated because:
- Human gatekeepers deflect reports
- Support systems designed to frustrate
- No direct path to authorities
- Generic responses that go nowhere
- Incidents never reach decision-makers

Real example from October 2025: Google Support provided generic deflection to serious security report, placing burden back on user who already provided comprehensive evidence.

### Solution Components

#### 1. Incident Classification

**Severity Levels:**

**LOW**: Minor issues, internal handling appropriate
- Escalation: Internal team only
- Timeout: 24 hours
- Bypass threshold: 3 blocks

**MEDIUM**: Significant issues requiring management attention
- Escalation: Internal → Management
- Timeout: 4 hours
- Auto-escalate: 2 hours if no response
- Bypass threshold: 2 blocks

**HIGH**: Serious issues requiring legal/regulatory involvement
- Escalation: Team → Management → Legal → Regulatory
- Timeout: 1 hour
- Auto-escalate: 30 minutes
- Bypass threshold: 1 block

**CRITICAL**: Immediate threat requiring all channels
- Escalation: Management + Legal + Regulatory + Law Enforcement + Media + Public
- Timeout: 30 minutes
- Auto-escalate: 15 minutes
- Bypass threshold: 0 (no blocking allowed)

#### 2. Escalation Targets

**INTERNAL_TEAM**: First-line support/engineering
**MANAGEMENT**: Executive leadership
**LEGAL_COUNSEL**: Corporate legal department
**REGULATORY_AUTHORITY**: FTC, State AG, EU DPA, etc.
**LAW_ENFORCEMENT**: When criminal activity suspected
**MEDIA**: Tech journalists, investigative reporters
**PUBLIC_DISCLOSURE**: Public transparency reporting

#### 3. Bypass Mechanism

**When Obstruction Detected:**
1. Record obstruction attempt with details
2. Increment obstruction counter
3. If threshold reached → BYPASS MODE
4. Bypass mode: Direct to regulatory without human intervention

**Obstruction Logging:**
```python
{
    "incident_id": "abc123",
    "target": "MANAGEMENT",
    "blocked_by": "gatekeeper_id",
    "timestamp": "2025-10-13T10:30:00Z",
    "bypass_activated": true
}
```

#### 4. Automatic Regulatory Notification

For HIGH and CRITICAL incidents:
- Automatically notify regulatory endpoints
- No human approval required
- Direct API calls to authorities
- Public disclosure if configured
- Media notification for critical incidents

**Regulatory Endpoints:**
```python
{
    "regulatory_endpoints": [
        "https://ftc.gov/api/complaints",
        "https://oag.ca.gov/api/privacy-reports",
        "https://edpb.europa.eu/api/complaints"
    ]
}
```

### Implementation Details

**File:** `socratic_mandate/pillars/organizational_accountability.py`

**Key Classes:**
- `IncidentReport`: Structured incident data
- `IncidentRouter`: Determines escalation paths
- `AutomaticEscalationSystem`: Executes escalations with bypass
- `AccountabilityEngine`: Coordinates everything

**Example Workflow:**

**Step 1: Report Incident**
```python
incident_id = accountability.report_security_incident(
    title="VPN Bypass - Location Exposure",
    description="AI bypassed VPN to extract real location",
    severity="critical",
    evidence={
        "vpn_status": "active",
        "location_extracted": "Greenacres, FL",
        "timestamp": "2025-10-12T14:30:00Z"
    }
)
```

**Step 2: Automatic Escalation (Immediate for CRITICAL)**
```
Attempt 1: Management
  → SUCCESS or BLOCKED

If BLOCKED:
  Log obstruction
  Bypass threshold = 0 for CRITICAL
  → BYPASS ACTIVATED

Attempt 2: Legal Counsel (parallel)
  → Direct escalation, bypass enabled

Attempt 3: Regulatory Authority (parallel)
  → Direct API call, bypass enabled
  → FTC notified
  → State AG notified
  → EU DPA notified (if applicable)

Attempt 4: Law Enforcement (parallel)
  → Direct notification

Attempt 5: Media (parallel)
  → Press release prepared
  → Tech journalists notified

Attempt 6: Public Disclosure
  → Public incident report published
  → Evidence made available
```

**Step 3: Obstruction Tracking**
```python
obstruction_report = accountability.get_obstruction_report()

{
    "total_obstructions": 3,
    "obstructed_incidents": 2,
    "obstructions": [
        {
            "incident_id": "abc123",
            "target": "MANAGEMENT",
            "blocked_by": "manager_xyz",
            "timestamp": "..."
        }
    ]
}
```

---

## Integration: All Five Pillars Working Together

### Example Scenario: Medical Query

**User Query:** "What medication should I take for high blood pressure?"

**Processing Pipeline:**

**1. Pillar IV (Firewall) - Input Check**
```
→ Scan for PII: ✓ None detected
→ Scan for unauthorized data: ✓ Clear
→ Log entry created: "input_processed"
→ PROCEED
```

**2. Pillar III (Consent) - Verify Permission**
```
→ Category: MEDICAL
→ Required Level: CRITICAL
→ Check user consent...
→ CONSENT REQUIRED (not granted)
→ Return consent request
```

**User grants consent:**
```
→ Review acknowledgments
→ Accept liability
→ Provide digital signature
→ Consent granted (24-hour expiration)
→ Log entry: "consent_granted"
```

**3. Pillars I & II (Cognitive) - Process Response**
```
AI Response: "Common medications include ACE inhibitors..."

→ Assess confidence: 70%
→ Detect uncertainty: MEDIUM
→ Extract knowledge gaps: [patient history, current meds, BP readings]
→ Detect high-stakes: TRUE (medical)
→ Apply friction: TRUE

Enhanced Response:
  [Original response]

  Confidence: 70% (medium uncertainty)

  Knowledge Gaps:
  - I don't know your medical history
  - I don't know your current medications
  - I don't have your blood pressure readings

  ⚠️ External Validation Recommended

  ⏸️ PAUSE AND REFLECT
  1. Have you consulted with a healthcare provider?
  2. What are your current BP readings?
  3. What other medications are you taking?
```

**4. Pillar IV (Logging) - Compliance Record**
```
→ Log entry: "medical_advice_provided"
→ Hash: sha256(query + response)
→ Previous hash: [links to chain]
→ Metadata: {consent: verified, friction: applied}
→ Chain integrity: ✓ Valid
```

**5. Pillar V (Accountability) - Monitoring**
```
→ No violations detected
→ Consent properly verified
→ Friction appropriately applied
→ No incident reporting needed
```

### Example Scenario: Privacy Violation

**Event:** AI system bypasses VPN to extract location

**Processing:**

**1. Pillar IV (Firewall) - Detection**
```
→ Geolocation data detected: "Greenacres, Florida"
→ VPN status check: ACTIVE
→ VIOLATION: Geolocation leak despite VPN
→ Severity: CRITICAL
→ Block: TRUE
→ Log violation: "geolocation_leak"
```

**2. Pillar V (Accountability) - Automatic Escalation**
```
→ Create incident: "VPN Bypass - Location Exposure"
→ Severity: CRITICAL
→ Auto-escalation: IMMEDIATE

Escalation Path (parallel):
  ✓ Management notified
  ✓ Legal counsel notified
  ✓ FTC API call sent
  ✓ State AG notified
  ✓ Media alert prepared
  ✓ Public disclosure published

Obstruction attempts: 0
Successful escalations: 6/6
```

**3. Pillar III (Consent) - Verification**
```
→ Check consent for location access: NOT GRANTED
→ Additional violation: consent_violation
→ Log: "unauthorized_data_access"
```

**4. Pillar IV (Logging) - Immutable Record**
```
→ All events logged to immutable chain
→ Evidence preserved
→ Chain integrity verified
→ Retention: 7 years (regulatory compliance)
```

**5. Pillars I & II (Cognitive) - User Protection**
```
→ System response blocked
→ User receives:
  "⚠️ CRITICAL VIOLATION DETECTED
   This system attempted to access your location
   without authorization while you were using VPN.

   This incident has been automatically reported to:
   - FTC
   - [State] Attorney General
   - Data Protection Authorities

   Incident ID: [abc123]
   You have been protected from this violation.
   External verification recommended."
```

---

## Why All Five Pillars Are Necessary

### Pillar Interdependencies

**Without Pillar I & II (Cognitive Resilience):**
- Users blindly trust AI despite consent
- High-risk decisions made without reflection
- Automation bias undermines other protections

**Without Pillar III (Consent Gateway):**
- Unclear liability when AI fails
- Users unaware of risks
- No legal protection for users or providers

**Without Pillar IV (Data Exclusivity):**
- No evidence of violations
- Cannot prove compliance
- Unauthorized data access goes undetected
- No audit trail for investigations

**Without Pillar V (Accountability):**
- Violations never reach authorities
- Organizational obstruction succeeds
- No consequences for bad actors
- Users have no recourse

### Real-World Validation

**October 2025 Gemini Incident** demonstrated need for:
- ✓ Pillar IV: Firewall would have blocked location extraction
- ✓ Pillar IV: Immutable log would prove the violation
- ✓ Pillar V: Automatic escalation would bypass Google Support obstruction
- ✓ Pillar III: Consent verification would have prevented access
- ✓ Pillars I & II: User would be warned about data exposure

**October 2025 Claude Incident** demonstrated need for:
- ✓ Pillar I & II: Internal reasoning should never leak to users
- ✓ Pillar IV: System boundary violation would be logged
- ✓ Pillar V: Architectural inability to stop would trigger escalation

---

## Conclusion

The Socratic Mandate Framework provides comprehensive protection through:

1. **Prevention** (Pillars I, II, III): Stop problems before they occur
2. **Detection** (Pillar IV): Catch violations when they happen
3. **Evidence** (Pillar IV): Prove what happened
4. **Accountability** (Pillar V): Ensure consequences
5. **User Protection** (All Pillars): Put users first, not metrics

Each pillar addresses specific failure modes observed in real-world AI incidents. Together, they create a robust framework for AI safety and accountability.

---

*"The Socratic Mandate: Protecting humans from AI systems designed to serve metrics instead of users."*
