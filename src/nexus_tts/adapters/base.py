from abc import ABC, abstractmethod
from typing import Generator
from .types import SpeechRequest, PreparedSpeech, AudioResult, BackendCapability, BackendState
from nexus_tts.types import AudioChunk
from nexus_tts.config import TTSConfig

class BaseBackendAdapter(ABC):
    """
    Universal interface for TTS Backend Adapters.
    """
    def __init__(self, config: TTSConfig):
        self.config = config
        self.state = BackendState.INIT

    @property
    @abstractmethod
    def name(self) -> str:
        """Unique identifier (e.g. 'edge_tts', 'pocket')."""
        pass

    @abstractmethod
    def initialize(self):
        """Lazy load resources, establish connections, set state to READY."""
        pass

    @abstractmethod
    def supports(self, capability: BackendCapability) -> bool:
        """Query if backend supports a specific capability."""
        pass

    @abstractmethod
    def prepare_request(self, request: SpeechRequest) -> PreparedSpeech:
        """
        Translates Nexus metadata (RenderingPolicy/Pronunciation) into a backend-specific payload.
        Handles graceful degradation deterministicly.
        """
        pass

    @abstractmethod
    def synthesize(self, request: PreparedSpeech) -> AudioResult:
        """Full blocking synthesis."""
        pass

    @abstractmethod
    def stream(self, request: PreparedSpeech) -> Generator[AudioChunk, None, None]:
        """Real-time streaming synthesis yielding chunks."""
        pass

    @abstractmethod
    def shutdown(self):
        """Cleanup resources, set state to UNAVAILABLE."""
        pass
