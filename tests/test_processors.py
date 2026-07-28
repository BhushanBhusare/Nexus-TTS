import unittest
import numpy as np
from nexus_tts.config import TTSConfig
from nexus_tts.types import AudioChunk
from nexus_tts.processors.builtin import LoudnessNormalizer, SilenceTrimmer, FadeProcessor, AudioValidator

class TestAudioProcessors(unittest.TestCase):
    def setUp(self):
        self.config = TTSConfig()
        self.config.loudness_target_lufs = -20.0
        self.config.silence_threshold_db = -40.0
        self.config.fade_in_ms = 10
        self.config.fade_out_ms = 10

    def test_loudness_normalizer(self):
        processor = LoudnessNormalizer(self.config)
        
        # Very quiet audio chunk
        audio = np.ones(24000, dtype=np.float32) * 0.001
        chunk = AudioChunk(audio=audio, sample_rate=24000)
        
        metadata = {}
        processed = processor.process(chunk, metadata)
        
        # Ensure it got louder
        self.assertTrue(np.max(np.abs(processed.audio)) > 0.001)
        self.assertTrue(metadata.get("normalization_applied", False))

    def test_silence_trimmer(self):
        processor = SilenceTrimmer(self.config)
        
        # Audio with silence at the edges (below -40dB is roughly 0.01 amplitude)
        silence = np.zeros(1000, dtype=np.float32)
        signal = np.ones(1000, dtype=np.float32) * 0.5
        audio = np.concatenate([silence, signal, silence])
        
        chunk = AudioChunk(audio=audio, sample_rate=24000)
        processed = processor.process(chunk, {})
        
        # Should trim 1000 zeros from both sides
        self.assertEqual(len(processed.audio), 1000)

    def test_fade_processor(self):
        processor = FadeProcessor(self.config)
        
        audio = np.ones(24000, dtype=np.float32)
        chunk = AudioChunk(audio=audio, sample_rate=24000, is_last=True)
        
        # Because chunk is both first (by default state) and last, it gets both fades
        processed = processor.process(chunk, {})
        
        # Check fade in
        self.assertAlmostEqual(processed.audio[0], 0.0, places=2)
        self.assertAlmostEqual(processed.audio[240], 1.0, places=2) # 10ms = 240 samples
        
        # Check fade out
        self.assertAlmostEqual(processed.audio[-1], 0.0, places=2)
        self.assertAlmostEqual(processed.audio[-241], 1.0, places=2)

    def test_audio_validator(self):
        processor = AudioValidator(self.config)
        
        audio = np.array([1.0, np.nan, 0.5], dtype=np.float32)
        chunk = AudioChunk(audio=audio, sample_rate=24000)
        
        metadata = {}
        processed = processor.process(chunk, metadata)
        
        self.assertFalse(np.isnan(processed.audio).any())
        self.assertEqual(processed.audio[1], 0.0)
        self.assertTrue(metadata.get("clipping_detected", False))
        self.assertIn("NaN values replaced with 0.0", metadata.get("warnings", []))

if __name__ == '__main__':
    unittest.main()
