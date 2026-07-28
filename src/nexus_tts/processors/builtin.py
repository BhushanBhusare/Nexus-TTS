import numpy as np
from typing import Dict, Any
import logging
from nexus_tts.types import AudioChunk
from nexus_tts.processors.base import BaseAudioProcessor

logger = logging.getLogger("TTS.Processors")

class LoudnessNormalizer(BaseAudioProcessor):
    @property
    def name(self) -> str:
        return "loudness_normalizer"

    def process(self, chunk: AudioChunk, metadata: Dict[str, Any]) -> AudioChunk:
        if len(chunk.audio) == 0:
            return chunk
            
        target_db = getattr(self.config, 'loudness_target_lufs', -23.0)
        
        # Simple RMS based normalization for latency-sensitive streaming
        rms = np.sqrt(np.mean(chunk.audio**2))
        if rms > 0:
            rms_db = 20 * np.log10(rms + 1e-9)
            gain_db = target_db - rms_db
            gain = 10 ** (gain_db / 20)
            
            chunk.audio = np.clip(chunk.audio * gain, -1.0, 1.0)
            metadata["normalization_applied"] = True
            
        return chunk

class SilenceTrimmer(BaseAudioProcessor):
    @property
    def name(self) -> str:
        return "silence_trimmer"

    def process(self, chunk: AudioChunk, metadata: Dict[str, Any]) -> AudioChunk:
        if len(chunk.audio) == 0:
            return chunk
            
        threshold_db = getattr(self.config, 'silence_threshold_db', -40.0)
        threshold_amp = 10 ** (threshold_db / 20)
        
        # Find non-silent segments
        mask = np.abs(chunk.audio) > threshold_amp
        if not np.any(mask):
            return AudioChunk(audio=np.array([], dtype=np.float32), sample_rate=chunk.sample_rate, text=chunk.text, is_last=chunk.is_last)
            
        start_idx = np.argmax(mask)
        end_idx = len(mask) - np.argmax(mask[::-1])
        
        chunk.audio = chunk.audio[start_idx:end_idx]
        return chunk

class FadeProcessor(BaseAudioProcessor):
    def __init__(self, config):
        super().__init__(config)
        self.is_first_chunk = True

    @property
    def name(self) -> str:
        return "fade_processor"

    def process(self, chunk: AudioChunk, metadata: Dict[str, Any]) -> AudioChunk:
        if len(chunk.audio) == 0:
            return chunk
            
        fade_in_ms = getattr(self.config, 'fade_in_ms', 10)
        fade_out_ms = getattr(self.config, 'fade_out_ms', 20)
        
        fade_in_samples = int((fade_in_ms / 1000.0) * chunk.sample_rate)
        fade_out_samples = int((fade_out_ms / 1000.0) * chunk.sample_rate)
        
        # Apply Fade In only to the absolute first chunk of a stream
        if self.is_first_chunk and fade_in_samples > 0 and len(chunk.audio) > fade_in_samples:
            fade_in = np.linspace(0.0, 1.0, fade_in_samples, dtype=np.float32)
            chunk.audio[:fade_in_samples] *= fade_in
            self.is_first_chunk = False
            
        # Apply Fade Out only to the last chunk
        if chunk.is_last and fade_out_samples > 0 and len(chunk.audio) > fade_out_samples:
            fade_out = np.linspace(1.0, 0.0, fade_out_samples, dtype=np.float32)
            chunk.audio[-fade_out_samples:] *= fade_out
            
            # Reset state for next stream
            self.is_first_chunk = True
            
        return chunk

class AudioValidator(BaseAudioProcessor):
    @property
    def name(self) -> str:
        return "audio_validator"

    def process(self, chunk: AudioChunk, metadata: Dict[str, Any]) -> AudioChunk:
        if len(chunk.audio) == 0:
            return chunk
            
        # Check for NaNs
        if np.isnan(chunk.audio).any():
            logger.warning("NaN values detected in audio stream. Replacing with zeros.")
            chunk.audio = np.nan_to_num(chunk.audio, nan=0.0)
            metadata.setdefault("warnings", []).append("NaN values replaced with 0.0")
            
        # Check for clipping
        if np.max(np.abs(chunk.audio)) >= 0.99:
            metadata["clipping_detected"] = True
            logger.warning("Audio clipping detected.")
            
        return chunk
