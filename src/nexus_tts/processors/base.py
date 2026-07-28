from abc import ABC, abstractmethod
from typing import Dict, Any
import numpy as np
from nexus_tts.types import AudioChunk
from nexus_tts.config import TTSConfig

class BaseAudioProcessor(ABC):
    """
    Base class for modular audio processors running post-synthesis.
    """
    def __init__(self, config: TTSConfig):
        self.config = config

    @property
    @abstractmethod
    def name(self) -> str:
        """Name of the processor for registry and tracking."""
        pass

    @abstractmethod
    def process(self, chunk: AudioChunk, metadata: Dict[str, Any]) -> AudioChunk:
        """
        Process an audio chunk. Returns the processed chunk.
        Can modify metadata dictionary in-place to log warnings or statuses.
        """
        pass
