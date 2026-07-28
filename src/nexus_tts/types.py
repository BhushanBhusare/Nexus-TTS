from dataclasses import dataclass, field
from typing import Optional, List
from enum import Enum
import numpy as np

class SpeechIntent(Enum):
    STATEMENT = "STATEMENT"
    QUESTION = "QUESTION"
    EXCLAMATION = "EXCLAMATION"
    COMMAND = "COMMAND"

class SpeechStructure(Enum):
    HEADING = "HEADING"
    BULLET_LIST = "BULLET_LIST"
    NUMBERED_LIST = "NUMBERED_LIST"
    QUOTE = "QUOTE"
    PARENTHETICAL = "PARENTHETICAL"

@dataclass
class SpeechDetectionResult:
    intent: SpeechIntent = SpeechIntent.STATEMENT
    structures: List[SpeechStructure] = field(default_factory=list)
    confidence: float = 1.0
    trigger_rule: str = "DEFAULT"
    sentence_boundary: bool = False
    reason: str = "Fallback to default statement."

@dataclass
class PronunciationMetadata:
    resolved_pronunciation: str
    source: str
    resolver: str
    confidence: float = 1.0
    cache_status: str = "MISS"

@dataclass
class TTSResult:
    """
    Result of a synthesis operation.
    """
    backend_used: str
    sample_rate: int = 24000
    duration: float = 0.0
    cached: bool = False
    file_path: Optional[str] = None
    audio_data: Optional[bytes] = None # Raw WAV bytes if needed for saving
    
@dataclass
class AudioChunk:
    """
    Internal unit of audio passed between Synth and Player.
    """
    audio: np.ndarray        # Float32 numpy array
    sample_rate: int
    text: str = ""           # Source text (for debug/events)
    is_last: bool = False    # End of stream marker
    metadata: dict = field(default_factory=dict) # Stream events, chunk timing, etc.

@dataclass
class NormalizationTrace:
    rule_name: str
    original_text: str
    normalized_text: str
    context_detected: str = "DEFAULT"

@dataclass
class TTSToken:
    """
    Structured representation of text within the pipeline.
    """
    text: str                # Current processed text
    original: str            # Original raw text
    type: str = "TEXT"       # TEXT, MATH, PATH, etc.
    locked: bool = False     # If True, subsequent layers skip this token
    metadata: dict = None    # Extra context
    trace: List[NormalizationTrace] = field(default_factory=list) # Trace history

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}

