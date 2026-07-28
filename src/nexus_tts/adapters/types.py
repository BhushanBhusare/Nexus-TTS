from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Dict, Any, List, Optional
import numpy as np
from nexus_tts.types import TTSToken

class BackendState(Enum):
    INIT = auto()
    READY = auto()
    UNAVAILABLE = auto()
    FAILED = auto()

class BackendCapability(Enum):
    STREAMING = auto()
    SSML = auto()
    SPEAKING_RATE = auto()
    PITCH_CONTROL = auto()
    EMPHASIS = auto()
    CUSTOM_PRONUNCIATION = auto()
    MULTILINGUAL = auto()
    VOICE_SWITCHING = auto()

class SpeakingStyleProfile(Enum):
    NEUTRAL = "neutral"
    NARRATION = "narration"
    ASSISTANT = "assistant"
    STORYTELLING = "storytelling"
    CUSTOMER_SUPPORT = "customer_support"

@dataclass
class VoiceProfile:
    """Strongly typed abstraction for HOW speech should be rendered."""
    profile_name: str
    speaking_style: SpeakingStyleProfile = SpeakingStyleProfile.NEUTRAL
    energy: float = 1.0
    expressiveness: float = 1.0
    language: str = "en"
    gender: Optional[str] = None
    default_rendering_preferences: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class SpeechRequest:
    """Stable boundary between NLP Pipeline and Adapter Framework"""
    tokens: List[TTSToken]
    raw_text: str
    voice_profile: VoiceProfile
    streaming_requested: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class PreparedSpeech:
    """Generic representation of a synthesized request, translated by the adapter"""
    backend_name: str
    payload: Any # Could be SSML str, JSON dict, phoneme arrays, etc.
    estimated_duration: Optional[float] = None

@dataclass
class AudioResult:
    """Strongly typed result from an adapter's synthesis"""
    audio_data: np.ndarray # Float32 numpy array
    sample_rate: int
    channels: int = 1
    duration: float = 0.0
    backend_used: str = ""
    processors_applied: List[str] = field(default_factory=list)
    normalization_applied: bool = False
    clipping_detected: bool = False
    warnings: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
