from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Dict, Any, Optional

class PauseLevel(Enum):
    NONE = auto()
    SHORT = auto()
    MEDIUM = auto()
    LONG = auto()

class EmphasisLevel(Enum):
    NONE = auto()
    MODERATE = auto()
    STRONG = auto()

class SpeakingStyle(Enum):
    NEUTRAL = auto()
    NARRATIVE = auto()
    URGENT = auto()
    EXCITED = auto()
    SAD = auto()
    ANGRY = auto()

class EndingBehavior(Enum):
    CONTINUE = auto()
    SENTENCE_END = auto()
    QUESTION_END = auto()
    EXCLAMATION_END = auto()

@dataclass
class PolicyContribution:
    rule_name: str
    priority: int
    pause_before: Optional[PauseLevel] = None
    pause_after: Optional[PauseLevel] = None
    speaking_rate: Optional[float] = None
    pitch_modifier: Optional[float] = None
    energy_modifier: Optional[float] = None
    emphasis: Optional[EmphasisLevel] = None
    speaking_style: Optional[SpeakingStyle] = None
    ending_behavior: Optional[EndingBehavior] = None
    reason: str = ""

@dataclass
class RenderingPolicy:
    pause_before: PauseLevel = PauseLevel.NONE
    pause_after: PauseLevel = PauseLevel.NONE
    speaking_rate: float = 1.0
    pitch_modifier: float = 1.0
    energy_modifier: float = 1.0
    emphasis: EmphasisLevel = EmphasisLevel.NONE
    speaking_style: SpeakingStyle = SpeakingStyle.NEUTRAL
    ending_behavior: EndingBehavior = EndingBehavior.CONTINUE
