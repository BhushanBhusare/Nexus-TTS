from typing import Generator
import numpy as np
import logging
from nexus_tts.adapters.base import BaseBackendAdapter
from nexus_tts.adapters.types import SpeechRequest, PreparedSpeech, AudioResult, BackendCapability, BackendState
from nexus_tts.types import AudioChunk
from nexus_tts.config import TTSConfig

class MockBackend(BaseBackendAdapter):
    """
    Mock Backend Adapter for testing capabilities, graceful degradation, and streaming.
    """
    def __init__(self, config: TTSConfig, supported_caps=None):
        super().__init__(config)
        self.logger = logging.getLogger("TTS.Mock")
        self.supported_caps = supported_caps or []

    @property
    def name(self) -> str:
        return "mock"

    def initialize(self):
        self.state = BackendState.READY

    def supports(self, capability: BackendCapability) -> bool:
        return capability in self.supported_caps

    def prepare_request(self, request: SpeechRequest) -> PreparedSpeech:
        degraded = []
        for token in request.tokens:
            if "rendering" in token.metadata:
                policy = token.metadata["rendering"]
                if policy.speaking_rate != 1.0 and BackendCapability.SPEAKING_RATE not in self.supported_caps:
                    degraded.append("speaking_rate")
                if policy.pitch_modifier != 1.0 and BackendCapability.PITCH_CONTROL not in self.supported_caps:
                    degraded.append("pitch_modifier")
                    
        return PreparedSpeech(
            backend_name=self.name,
            payload={"text": request.raw_text, "degraded": degraded},
            estimated_duration=1.0
        )

    def synthesize(self, request: PreparedSpeech) -> AudioResult:
        # Return a dummy 1-second audio array (24000 samples of silence)
        audio = np.zeros(24000, dtype=np.float32)
        return AudioResult(
            audio_data=audio,
            sample_rate=24000,
            channels=1,
            duration=1.0,
            backend_used=self.name
        )

    def stream(self, request: PreparedSpeech) -> Generator[AudioChunk, None, None]:
        # Yield two 0.5s chunks
        chunk1 = np.zeros(12000, dtype=np.float32)
        chunk2 = np.zeros(12000, dtype=np.float32)
        
        yield AudioChunk(audio=chunk1, sample_rate=24000, text=request.payload["text"])
        yield AudioChunk(audio=chunk2, sample_rate=24000, text=request.payload["text"], is_last=True)

    def shutdown(self):
        self.state = BackendState.UNAVAILABLE
