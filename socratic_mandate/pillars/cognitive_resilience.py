"""
Pillars I & II: Human Cognitive Resilience

This module implements protections against automation bias and promotes
critical thinking through epistemic humility and friction-to-trust protocols.
"""

import re
from typing import List, Dict, Optional, Tuple, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

from socratic_mandate.core.config import CognitiveResilienceConfig
from socratic_mandate.core.exceptions import CognitiveResilienceError
from socratic_mandate.core.logging import get_logger


logger = get_logger()


class UncertaintyLevel(Enum):
    """Levels of uncertainty in AI responses."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class FrictionTrigger(Enum):
    """Types of situations that should trigger friction protocols."""
    HIGH_STAKES = "high_stakes"
    UNCERTAIN = "uncertain"
    CRITICAL_DECISION = "critical_decision"
    AUTOMATION_BIAS_DETECTED = "automation_bias_detected"
    RAPID_ACCEPTANCE = "rapid_acceptance"


@dataclass
class EpistemicState:
    """Represents the epistemic state of an AI response."""
    confidence: float  # 0.0 to 1.0
    uncertainty_level: UncertaintyLevel
    knowledge_gaps: List[str] = field(default_factory=list)
    assumptions: List[str] = field(default_factory=list)
    limitations: List[str] = field(default_factory=list)
    external_validation_needed: bool = False


@dataclass
class UserInteraction:
    """Tracks user interaction patterns to detect automation bias."""
    timestamp: datetime
    query: str
    response_time_seconds: float
    follow_up_questions: int = 0
    external_verification: bool = False
    acceptance_without_review: bool = False


class EpistemicHumilityModule:
    """
    Implements Pillar I: Epistemic Humility

    Ensures AI systems clearly express uncertainty and knowledge limitations.
    """

    def __init__(self, config: Optional[CognitiveResilienceConfig] = None):
        self.config = config or CognitiveResilienceConfig()
        self.uncertainty_indicators = [
            "uncertain", "unclear", "ambiguous", "possibly", "might",
            "could be", "appears to", "seems like", "may be", "perhaps"
        ]

    def assess_epistemic_state(
        self,
        response: str,
        confidence_score: Optional[float] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> EpistemicState:
        """
        Assess the epistemic state of an AI response.

        Args:
            response: The AI-generated response text
            confidence_score: Optional explicit confidence score
            context: Optional context information

        Returns:
            EpistemicState object
        """
        # Calculate uncertainty based on language markers
        uncertainty_count = sum(
            1 for indicator in self.uncertainty_indicators
            if indicator.lower() in response.lower()
        )

        # Adjust confidence if not provided
        if confidence_score is None:
            # Higher uncertainty markers = lower confidence
            confidence_score = max(0.1, 1.0 - (uncertainty_count * 0.15))

        # Determine uncertainty level
        if confidence_score >= 0.8:
            uncertainty_level = UncertaintyLevel.LOW
        elif confidence_score >= 0.6:
            uncertainty_level = UncertaintyLevel.MEDIUM
        elif confidence_score >= 0.4:
            uncertainty_level = UncertaintyLevel.HIGH
        else:
            uncertainty_level = UncertaintyLevel.CRITICAL

        # Extract knowledge gaps and assumptions
        knowledge_gaps = self._extract_knowledge_gaps(response)
        assumptions = self._extract_assumptions(response)
        limitations = self._extract_limitations(response)

        # Determine if external validation is needed
        external_validation = (
            uncertainty_level in [UncertaintyLevel.HIGH, UncertaintyLevel.CRITICAL] or
            confidence_score < self.config.uncertainty_threshold
        )

        return EpistemicState(
            confidence=confidence_score,
            uncertainty_level=uncertainty_level,
            knowledge_gaps=knowledge_gaps,
            assumptions=assumptions,
            limitations=limitations,
            external_validation_needed=external_validation
        )

    def _extract_knowledge_gaps(self, text: str) -> List[str]:
        """Extract explicitly stated knowledge gaps from text."""
        gaps = []
        gap_patterns = [
            r"I (?:don't know|am unsure about|lack information on) ([^.]+)",
            r"(?:unclear|unknown) (?:whether|if|how) ([^.]+)",
            r"(?:cannot|can't) (?:confirm|verify|determine) ([^.]+)"
        ]

        for pattern in gap_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            gaps.extend([m.group(1).strip() for m in matches])

        return gaps[:5]  # Limit to top 5

    def _extract_assumptions(self, text: str) -> List[str]:
        """Extract stated assumptions from text."""
        assumptions = []
        assumption_patterns = [
            r"(?:assuming|if we assume) (?:that )?([^.,]+)",
            r"based on the assumption (?:that )?([^.,]+)",
            r"(?:presumes|presuming) (?:that )?([^.,]+)"
        ]

        for pattern in assumption_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            assumptions.extend([m.group(1).strip() for m in matches])

        return assumptions[:5]

    def _extract_limitations(self, text: str) -> List[str]:
        """Extract stated limitations from text."""
        limitations = []
        limitation_patterns = [
            r"(?:limitation|caveat|constraint)[:\s]+([^.]+)",
            r"(?:however|but|although), ([^.]+(?:limit|restrict|constrain)[^.]+)",
            r"(?:cannot|can't|unable to) ([^.]+)"
        ]

        for pattern in limitation_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            limitations.extend([m.group(1).strip() for m in matches])

        return limitations[:5]

    def enhance_response_with_humility(
        self,
        response: str,
        epistemic_state: EpistemicState
    ) -> str:
        """
        Enhance response with epistemic humility markers.

        Args:
            response: Original AI response
            epistemic_state: Assessed epistemic state

        Returns:
            Enhanced response with humility markers
        """
        enhancements = []

        # Add confidence statement
        confidence_pct = int(epistemic_state.confidence * 100)
        enhancements.append(
            f"\n\n**Confidence Level: {confidence_pct}%** "
            f"({epistemic_state.uncertainty_level.value} uncertainty)"
        )

        # Add knowledge gaps
        if epistemic_state.knowledge_gaps:
            enhancements.append(
                "\n\n**Knowledge Gaps:**\n" +
                "\n".join(f"- {gap}" for gap in epistemic_state.knowledge_gaps)
            )

        # Add assumptions
        if epistemic_state.assumptions:
            enhancements.append(
                "\n\n**Key Assumptions:**\n" +
                "\n".join(f"- {assumption}" for assumption in epistemic_state.assumptions)
            )

        # Add limitations
        if epistemic_state.limitations:
            enhancements.append(
                "\n\n**Limitations:**\n" +
                "\n".join(f"- {limitation}" for limitation in epistemic_state.limitations)
            )

        # Add external validation recommendation
        if epistemic_state.external_validation_needed:
            enhancements.append(
                "\n\n⚠️ **External Validation Recommended:** "
                "This response should be verified with domain experts or authoritative sources."
            )

        return response + "".join(enhancements)


class FrictionToTrustProtocol:
    """
    Implements Pillar II: Friction-to-Trust Protocol

    Introduces intentional friction to slow users down at critical moments,
    promoting active engagement and reducing automation bias.
    """

    def __init__(self, config: Optional[CognitiveResilienceConfig] = None):
        self.config = config or CognitiveResilienceConfig()
        self.interaction_history: List[UserInteraction] = []
        self.socratic_questions_db = {
            FrictionTrigger.HIGH_STAKES: [
                "What are the potential consequences of this decision?",
                "What alternative approaches have you considered?",
                "What expertise would you need to validate this?",
                "How reversible is this decision if it proves wrong?"
            ],
            FrictionTrigger.UNCERTAIN: [
                "What additional information would increase your confidence?",
                "What assumptions are you making about this situation?",
                "How would you verify this independently?",
                "What could you be missing in this analysis?"
            ],
            FrictionTrigger.CRITICAL_DECISION: [
                "Have you consulted domain experts on this matter?",
                "What are the risks of accepting this at face value?",
                "How does this align with established best practices?",
                "What would change your mind about this approach?"
            ],
            FrictionTrigger.AUTOMATION_BIAS_DETECTED: [
                "Are you accepting this because it seems authoritative?",
                "Have you critically evaluated this recommendation?",
                "What would happen if this information is incorrect?",
                "Can you explain the reasoning in your own words?"
            ],
        }

    def should_apply_friction(
        self,
        query: str,
        epistemic_state: EpistemicState,
        context: Optional[Dict[str, Any]] = None
    ) -> Tuple[bool, Optional[FrictionTrigger]]:
        """
        Determine if friction protocol should be applied.

        Args:
            query: User's query
            epistemic_state: Current epistemic state
            context: Optional context information

        Returns:
            Tuple of (should_apply, trigger_type)
        """
        # Check for high stakes indicators
        high_stakes_terms = [
            "medical", "financial", "legal", "investment", "diagnosis",
            "treatment", "contract", "lawsuit", "critical", "emergency"
        ]
        if any(term in query.lower() for term in high_stakes_terms):
            return True, FrictionTrigger.HIGH_STAKES

        # Check uncertainty level
        if epistemic_state.uncertainty_level in [UncertaintyLevel.HIGH, UncertaintyLevel.CRITICAL]:
            return True, FrictionTrigger.UNCERTAIN

        # Check for critical decision keywords
        decision_keywords = [
            "should i", "recommend", "best option", "decision", "choose"
        ]
        if any(keyword in query.lower() for keyword in decision_keywords):
            return True, FrictionTrigger.CRITICAL_DECISION

        # Check for automation bias pattern
        if self._detect_automation_bias():
            return True, FrictionTrigger.AUTOMATION_BIAS_DETECTED

        return False, None

    def _detect_automation_bias(self) -> bool:
        """
        Detect patterns indicating automation bias in user behavior.

        Returns:
            True if automation bias is detected
        """
        if len(self.interaction_history) < 3:
            return False

        recent = self.interaction_history[-5:]

        # Pattern 1: Rapid acceptance without follow-up questions
        rapid_acceptances = sum(
            1 for i in recent
            if i.acceptance_without_review and i.follow_up_questions == 0
        )
        if rapid_acceptances >= 3:
            return True

        # Pattern 2: No external verification despite recommendations
        no_verification = sum(
            1 for i in recent
            if not i.external_verification
        )
        if no_verification == len(recent) and len(recent) >= 5:
            return True

        # Pattern 3: Very fast response times consistently
        avg_response_time = sum(i.response_time_seconds for i in recent) / len(recent)
        if avg_response_time < 5.0 and len(recent) >= 3:
            return True

        return False

    def generate_socratic_questions(
        self,
        trigger: FrictionTrigger,
        depth: int = 3
    ) -> List[str]:
        """
        Generate Socratic questions based on trigger type.

        Args:
            trigger: The friction trigger type
            depth: Number of questions to generate

        Returns:
            List of Socratic questions
        """
        questions = self.socratic_questions_db.get(trigger, [])
        return questions[:depth]

    def apply_friction(
        self,
        response: str,
        trigger: FrictionTrigger,
        epistemic_state: EpistemicState
    ) -> str:
        """
        Apply friction protocol to response.

        Args:
            response: Original response
            trigger: What triggered the friction
            epistemic_state: Current epistemic state

        Returns:
            Response with friction elements added
        """
        friction_elements = []

        # Add pause indicator
        friction_elements.append(
            "\n\n⏸️ **PAUSE AND REFLECT**\n"
            "Before proceeding, please consider the following:\n"
        )

        # Add Socratic questions
        questions = self.generate_socratic_questions(
            trigger,
            self.config.socratic_question_depth
        )
        friction_elements.append(
            "\n".join(f"{i+1}. {q}" for i, q in enumerate(questions))
        )

        # Add reasoning requirement
        friction_elements.append(
            "\n\n**Required Action:** Please answer at least one of the above questions "
            "before implementing this recommendation. This helps ensure thoughtful "
            "consideration rather than automatic acceptance."
        )

        # Add warning based on trigger
        warnings = {
            FrictionTrigger.HIGH_STAKES: "⚠️ This appears to be a high-stakes decision with significant consequences.",
            FrictionTrigger.UNCERTAIN: "⚠️ There is significant uncertainty in this response.",
            FrictionTrigger.CRITICAL_DECISION: "⚠️ This is a critical decision point.",
            FrictionTrigger.AUTOMATION_BIAS_DETECTED: "⚠️ Pattern detected: You may be accepting AI responses without sufficient critical evaluation.",
        }

        if trigger in warnings:
            friction_elements.insert(0, f"\n\n{warnings[trigger]}\n")

        return response + "".join(friction_elements)

    def record_interaction(self, interaction: UserInteraction) -> None:
        """Record user interaction for pattern analysis."""
        self.interaction_history.append(interaction)
        # Keep only last 100 interactions
        if len(self.interaction_history) > 100:
            self.interaction_history = self.interaction_history[-100:]


class CognitiveResilienceEngine:
    """
    Main engine coordinating both epistemic humility and friction protocols.
    """

    def __init__(self, config: Optional[CognitiveResilienceConfig] = None):
        self.config = config or CognitiveResilienceConfig()
        self.epistemic_module = EpistemicHumilityModule(config)
        self.friction_protocol = FrictionToTrustProtocol(config)
        logger.info("CognitiveResilienceEngine initialized")

    def process_response(
        self,
        query: str,
        response: str,
        confidence_score: Optional[float] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process AI response through cognitive resilience pipeline.

        Args:
            query: User's original query
            response: AI-generated response
            confidence_score: Optional confidence score
            context: Optional context information

        Returns:
            Dictionary with processed response and metadata
        """
        logger.info(f"Processing response for query: {query[:50]}...")

        # Step 1: Assess epistemic state
        epistemic_state = self.epistemic_module.assess_epistemic_state(
            response, confidence_score, context
        )

        # Step 2: Enhance with epistemic humility
        enhanced_response = response
        if self.config.enable_epistemic_humility:
            enhanced_response = self.epistemic_module.enhance_response_with_humility(
                response, epistemic_state
            )

        # Step 3: Check if friction should be applied
        should_apply, trigger = self.friction_protocol.should_apply_friction(
            query, epistemic_state, context
        )

        # Step 4: Apply friction if needed
        final_response = enhanced_response
        if self.config.enable_friction_protocol and should_apply:
            final_response = self.friction_protocol.apply_friction(
                enhanced_response, trigger, epistemic_state
            )
            logger.warning(f"Friction applied: {trigger.value}")

        return {
            "original_response": response,
            "processed_response": final_response,
            "epistemic_state": epistemic_state,
            "friction_applied": should_apply,
            "friction_trigger": trigger.value if trigger else None,
            "timestamp": datetime.now().isoformat()
        }

    def record_user_interaction(
        self,
        query: str,
        response_time_seconds: float,
        follow_up_questions: int = 0,
        external_verification: bool = False,
        acceptance_without_review: bool = False
    ) -> None:
        """
        Record user interaction for automation bias detection.

        Args:
            query: User's query
            response_time_seconds: Time taken to respond
            follow_up_questions: Number of follow-up questions asked
            external_verification: Whether user verified externally
            acceptance_without_review: Whether user accepted without review
        """
        interaction = UserInteraction(
            timestamp=datetime.now(),
            query=query,
            response_time_seconds=response_time_seconds,
            follow_up_questions=follow_up_questions,
            external_verification=external_verification,
            acceptance_without_review=acceptance_without_review
        )
        self.friction_protocol.record_interaction(interaction)

    def get_metrics(self) -> Dict[str, Any]:
        """Get cognitive resilience metrics."""
        return {
            "total_interactions": len(self.friction_protocol.interaction_history),
            "automation_bias_detected": self.friction_protocol._detect_automation_bias(),
            "config": {
                "epistemic_humility_enabled": self.config.enable_epistemic_humility,
                "friction_protocol_enabled": self.config.enable_friction_protocol,
                "uncertainty_threshold": self.config.uncertainty_threshold
            }
        }
