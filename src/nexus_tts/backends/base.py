from abc import ABC, abstractmethod
from typing import Generator
from nexus_tts.config import TTSConfig
from nexus_tts.types import TTSResult
import numpy as np

class BaseTTSBackend(ABC):
    """
    Abstract Interface for TTS Drivers.
    """
    def __init__(self, config: TTSConfig):
        self.config = config

    @property
    @abstractmethod
    def name(self) -> str:
        """Unique identifier (e.g. 'edge', 'sherpa')."""
        pass

    def load(self):
        """Lazy load resources (models, connections)."""
        pass

    def warmup(self):
        """Prepare for synthesis (optional)."""
        pass

    @abstractmethod
    def synthesize(self, text: str) -> TTSResult:
        """
        Generate full audio for text.
        Returns: TTSResult containing audio_data.
        """
        pass
    
    @abstractmethod
    def get_stream_format(self):
        """
        Returns tuple (channels, sample_width, frame_rate)
        """
        pass
