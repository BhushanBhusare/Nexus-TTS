import logging
from typing import List, Dict, Any
from nexus_tts.types import AudioChunk
from nexus_tts.config import TTSConfig
from nexus_tts.processors.base import BaseAudioProcessor
from nexus_tts.processors.builtin import LoudnessNormalizer, SilenceTrimmer, FadeProcessor, AudioValidator

logger = logging.getLogger("TTS.ProcessorPipeline")

class ProcessorPipeline:
    """
    Manages the chain of audio processors.
    """
    def __init__(self, config: TTSConfig):
        self.config = config
        self.processors: List[BaseAudioProcessor] = []
        self._initialize_processors()

    def _initialize_processors(self):
        # Configuration-driven registration
        registry = {
            "silence_trimmer": SilenceTrimmer,
            "loudness_normalizer": LoudnessNormalizer,
            "fade_processor": FadeProcessor,
            "audio_validator": AudioValidator
        }
        
        active_names = getattr(self.config, 'active_processors', tuple())
        for name in active_names:
            if name in registry:
                self.processors.append(registry[name](self.config))
                logger.info(f"Loaded Audio Processor: {name}")
            else:
                logger.warning(f"Audio Processor '{name}' not found in registry.")

    def process(self, chunk: AudioChunk, metadata: Dict[str, Any]) -> AudioChunk:
        """
        Runs the chunk through the configured processing chain.
        """
        for processor in self.processors:
            try:
                chunk = processor.process(chunk, metadata)
                # Keep track of applied processors
                if "processors_applied" not in metadata:
                    metadata["processors_applied"] = []
                if processor.name not in metadata["processors_applied"]:
                    metadata["processors_applied"].append(processor.name)
            except Exception as e:
                # Isolate failure, report error, continue when safe
                logger.error(f"Processor '{processor.name}' failed: {e}. Preserving original chunk.")
                
        return chunk
