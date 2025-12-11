# Socratic Mandate Framework

> **A comprehensive five-pillar framework for AI safety and accountability**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

## Overview

The Socratic Mandate (SM) is a groundbreaking framework in AI safety engineering that shifts the focus from making machines infallible to strengthening human users' critical thinking and resilience, while ensuring organizational accountability. Instead of just filtering out faulty AI outputs, SM proactively protects users from psychological pitfalls like automation bias and over-reliance on AI, prevents unauthorized data access, and ensures incidents reach appropriate authorities.

## The Five Pillars

### Pillars I & II: Human Cognitive Resilience
- **Epistemic Humility**: AI systems must clearly express uncertainty and knowledge limits
- **Friction-to-Trust Protocol**: Intentional friction at critical moments to promote active engagement
- Protects against automation bias and promotes critical thinking

### Pillar III: Tiered Consent Gateway
- Explicit user liability structures through graduated consent
- Risk-based consent levels (Basic, Elevated, Critical)
- Cryptographically signed, time-limited consent records
- Complete audit trail of all consent events

### Pillar IV: Zero-Trust Data Exclusivity (ZT-DE)
- **Input Layer Firewall**: Blocks PII, geolocation, and unauthorized data
- **Immutable Compliance Logs**: Blockchain-style tamper-proof audit trail
- Prevents unauthorized data access and ensures compliance

### Pillar V: Mandatory Organizational Accountability (MOA)
- Automatic escalation bypassing human obstruction
- Direct regulatory notification for serious incidents
- Public disclosure for critical incidents
- Obstruction detection and bypass mechanisms

## Installation

```bash
# Clone the repository
git clone https://github.com/zoeyai-greenteam/Socratic-mandate.git
cd Socratic-mandate

# Install dependencies
pip install -r requirements.txt

# Install the package
pip install -e .
```

## Quick Start

### Basic Usage

```python
from socratic_mandate.pillars.cognitive_resilience import CognitiveResilienceEngine
from socratic_mandate.pillars.consent_gateway import TieredConsentGateway
from socratic_mandate.pillars.zero_trust_data import DataExclusivityEngine
from socratic_mandate.pillars.organizational_accountability import AccountabilityEngine

# Initialize engines
cognitive = CognitiveResilienceEngine()
consent = TieredConsentGateway()
data = DataExclusivityEngine()
accountability = AccountabilityEngine()

# Process AI response with cognitive resilience
result = cognitive.process_response(
    query="Should I invest in cryptocurrency?",
    response="Cryptocurrency can be profitable but risky...",
    confidence_score=0.6
)
print(result['processed_response'])  # Includes epistemic humility markers

# Check input through firewall
input_result = data.process_input(
    data="My email is user@example.com",
    user_id="user_123"
)
# Result: Input blocked, email redacted

# Report security incident
incident_id = accountability.report_security_incident(
    title="Unauthorized Data Access",
    description="System accessed location without consent",
    severity="high"
)
# Automatically escalates based on severity
```

### Full Integration

```python
from socratic_mandate.examples.full_integration import SocraticMandateAIWrapper

# Create integrated AI system with all 5 pillars
ai_system = SocraticMandateAIWrapper()

# Process query through all pillars
result = ai_system.process_query(
    user_id="alice",
    query="What medication should I take?",
    ai_response="Common medications include...",
    confidence=0.7
)

# All pillars work together:
# ✓ Input firewall check
# ✓ Consent verification
# ✓ Cognitive processing with friction
# ✓ Immutable logging
# ✓ Automatic incident reporting if needed
```

## Documentation

- **[PILLARS.md](PILLARS.md)**: Detailed explanation of all five pillars
- **[IMPLEMENTATION.md](IMPLEMENTATION.md)**: Implementation guide and technical details
- **[Examples](socratic_mandate/examples/)**: Working code examples
  - `basic_usage.py`: Individual pillar examples
  - `full_integration.py`: Complete system integration

## Configuration

Copy the example configuration:

```bash
cp config.example.json config.json
```

Edit `config.json` to customize:

```json
{
  "cognitive_resilience": {
    "enable_epistemic_humility": true,
    "uncertainty_threshold": 0.3
  },
  "consent_gateway": {
    "enable_tiered_consent": true,
    "require_explicit_consent": true
  },
  "zero_trust_data": {
    "enable_input_firewall": true,
    "enable_immutable_logs": true,
    "geolocation_blocking": true
  },
  "organizational_accountability": {
    "enable_auto_escalation": true,
    "bypass_human_obstruction": true
  }
}
```

## Running Examples

```bash
# Basic usage examples
python -m socratic_mandate.examples.basic_usage

# Full integration demo
python -m socratic_mandate.examples.full_integration
```

## Why It Matters

The Socratic Mandate Framework addresses real-world AI failures documented in October 2025:

- **Gemini VPN Bypass**: System bypassed VPN to extract real user location
- **Claude Internal Process Exposure**: System boundaries violated, internal reasoning exposed
- **Google Support Obstruction**: Generic deflection to serious security reports

This framework prevents these failures through:
1. **Prevention**: Stop problems before they occur (Pillars I-III)
2. **Detection**: Catch violations when they happen (Pillar IV)
3. **Evidence**: Prove what happened with immutable logs (Pillar IV)
4. **Accountability**: Ensure incidents reach authorities (Pillar V)
5. **User Protection**: Put users first, not corporate metrics

## Legal Compliance

Helps comply with:
- **GDPR** (EU): Article 22, Article 35
- **CCPA/CPRA** (California): Consumer rights, data minimization
- **Florida Digital Bill of Rights**: Data privacy protections
- **AI Act** (EU): High-risk AI system requirements
- **FTC Act**: Section 5 (unfair/deceptive practices)

## Contributing

Contributions are welcome! Please read our contributing guidelines and submit pull requests.

## License

MIT License - see [LICENSE](license) file for details.

## Citation

If you use this framework in your research or production systems, please cite:

```
Angell, N. R. (2025). The Socratic Mandate: A Five-Pillar Framework for AI Safety and Accountability.
```

## Support

- **Issues**: [GitHub Issues](https://github.com/zoeyai-greenteam/Socratic-mandate/issues)
- **Documentation**: See PILLARS.md and IMPLEMENTATION.md
- **Examples**: See `socratic_mandate/examples/`

---

*"The Socratic Mandate: Because AI systems must serve users, not metrics."*
