from typing import Dict, Any, Optional
from .registry import RenderingRule
from .types import PolicyContribution, PauseLevel, EmphasisLevel, SpeakingStyle, EndingBehavior
from ..types import SpeechIntent, SpeechStructure

class IntentRenderingRule(RenderingRule):
    """Priority 20: Sets base ending behaviors and pauses based on syntactic intent."""
    def __init__(self):
        super().__init__("IntentPolicyRule", 20)

    def evaluate(self, token: Any, context: Dict[str, Any]) -> Optional[PolicyContribution]:
        if 'speech_metadata' not in token.metadata:
            return None
            
        metadata = token.metadata['speech_metadata']
        contribution = PolicyContribution(rule_name=self.name, priority=self.priority)
        
        # Determine ending behavior and pauses
        if metadata.sentence_boundary:
            if metadata.intent == SpeechIntent.QUESTION:
                contribution.ending_behavior = EndingBehavior.QUESTION_END
                contribution.pause_after = PauseLevel.MEDIUM
                contribution.reason = "Question boundary"
            elif metadata.intent == SpeechIntent.EXCLAMATION:
                contribution.ending_behavior = EndingBehavior.EXCLAMATION_END
                contribution.pause_after = PauseLevel.SHORT
                contribution.emphasis = EmphasisLevel.MODERATE
                contribution.reason = "Exclamation boundary"
            elif metadata.intent == SpeechIntent.COMMAND:
                contribution.ending_behavior = EndingBehavior.SENTENCE_END
                contribution.pause_after = PauseLevel.SHORT
                contribution.emphasis = EmphasisLevel.STRONG
                contribution.reason = "Command boundary"
            else:
                contribution.ending_behavior = EndingBehavior.SENTENCE_END
                contribution.pause_after = PauseLevel.MEDIUM
                contribution.reason = "Statement boundary"
                
        # Structural overrides
        if SpeechStructure.HEADING in metadata.structures:
            contribution.pause_before = PauseLevel.LONG
            contribution.pause_after = PauseLevel.LONG
            contribution.emphasis = EmphasisLevel.STRONG
            contribution.reason = "Heading structure"
        elif SpeechStructure.BULLET_LIST in metadata.structures or SpeechStructure.NUMBERED_LIST in metadata.structures:
            contribution.pause_before = PauseLevel.SHORT
            contribution.pause_after = PauseLevel.SHORT
            contribution.reason = "List item structure"
        elif SpeechStructure.PARENTHETICAL in metadata.structures:
            contribution.pause_before = PauseLevel.SHORT
            contribution.pause_after = PauseLevel.SHORT
            contribution.speaking_rate = 1.1
            contribution.pitch_modifier = 0.9
            contribution.reason = "Parenthetical structure"
        elif SpeechStructure.QUOTE in metadata.structures:
            contribution.pause_before = PauseLevel.SHORT
            contribution.pause_after = PauseLevel.SHORT
            contribution.speaking_style = SpeakingStyle.NARRATIVE
            contribution.reason = "Quote structure"
            
        # Only return if we actually set something
        if any(v is not None for k, v in contribution.__dict__.items() if k not in ('rule_name', 'priority', 'reason')):
            return contribution
        return None


class EmotionRenderingRule(RenderingRule):
    """Priority 50: High priority rule that overrides rate, pitch, and style based on emotion."""
    def __init__(self):
        super().__init__("EmotionPolicyRule", 50)

    def evaluate(self, token: Any, context: Dict[str, Any]) -> Optional[PolicyContribution]:
        sentiment = context.get('sentiment_score', 0.0)
        is_urgent = context.get('is_urgent', False)
        explicit_emotion = context.get('explicit_emotion', None)
        
        contribution = PolicyContribution(rule_name=self.name, priority=self.priority)
        has_contribution = False
        
        if is_urgent:
            contribution.speaking_rate = 1.2
            contribution.pitch_modifier = 1.1
            contribution.energy_modifier = 1.2
            contribution.speaking_style = SpeakingStyle.URGENT
            contribution.reason = "Urgent context detected"
            has_contribution = True
        elif explicit_emotion == 'sad' or sentiment < -0.4:
            contribution.speaking_rate = 0.8
            contribution.pitch_modifier = 0.9
            contribution.energy_modifier = 0.8
            contribution.speaking_style = SpeakingStyle.SAD
            contribution.reason = f"Sad/Negative emotion (sentiment={sentiment})"
            has_contribution = True
        elif explicit_emotion in ['happy', 'excited'] or sentiment > 0.4:
            contribution.speaking_rate = 1.1
            contribution.pitch_modifier = 1.2
            contribution.energy_modifier = 1.1
            contribution.speaking_style = SpeakingStyle.EXCITED
            contribution.reason = f"Happy/Positive emotion (sentiment={sentiment})"
            has_contribution = True
        elif explicit_emotion == 'angry':
            contribution.speaking_rate = 1.15
            contribution.pitch_modifier = 0.8
            contribution.energy_modifier = 1.3
            contribution.speaking_style = SpeakingStyle.ANGRY
            contribution.emphasis = EmphasisLevel.STRONG
            contribution.reason = "Angry emotion detected"
            has_contribution = True
            
        if has_contribution:
            return contribution
        return None


class ContextRenderingRule(RenderingRule):
    """Priority 30: Adjusts rendering based on token types (e.g., slowing down numbers/acronyms)."""
    def __init__(self):
        super().__init__("ContextPolicyRule", 30)
        
    def evaluate(self, token: Any, context: Dict[str, Any]) -> Optional[PolicyContribution]:
        contribution = PolicyContribution(rule_name=self.name, priority=self.priority)
        
        # Slow down pronunciation of acronyms, math, scientific data so TTS says it clearly
        if token.type in ["SCIENTIFIC", "MATH_POWER", "TIME", "RATIO", "VERSION", "DECIMAL"]:
            contribution.speaking_rate = 0.9
            contribution.emphasis = EmphasisLevel.MODERATE
            contribution.reason = f"Clarifying complex context type: {token.type}"
            return contribution
            
        return None
