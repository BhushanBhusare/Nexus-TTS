import unittest
import threading
import numpy as np
from unittest.mock import MagicMock, patch

from nexus_tts.config import TTSConfig
from nexus_tts.adapters.types import SpeechRequest, VoiceProfile, BackendState
from nexus_tts.types import TTSToken
from nexus_tts.rendering.types import RenderingPolicy, PauseLevel
from nexus_tts.backends.pocket_backend import PocketBackend

class TestPocketBackend(unittest.TestCase):
    def setUp(self):
        self.config = TTSConfig()
        self.config.pocket_voices = {"MALE_1": "marius", "FEMALE_1": "alba"}
        self.config.pocket_default_voice = "alba"

    @patch('tts.backends.pocket_backend.TTSModel')
    def test_initialization_and_thread_safety(self, mock_tts_model):
        mock_instance = MagicMock()
        mock_instance.sample_rate = 24000
        mock_tts_model.load_model.return_value = mock_instance
        
        mock_voice_manager = MagicMock()
        mock_voice_manager.get_asset_for_profile.return_value = MagicMock(asset_id="mock_asset", model_path="mock_path")
        backend = PocketBackend(self.config, mock_voice_manager)
        
        threads = []
        for _ in range(5):
            t = threading.Thread(target=backend.initialize)
            threads.append(t)
            t.start()
            
        for t in threads:
            t.join()
            
        mock_tts_model.load_model.assert_called_once()
        self.assertEqual(backend.state, BackendState.READY)
        self.assertEqual(backend.model, mock_instance)

    @patch('tts.backends.pocket_backend.TTSModel')
    def test_voice_loading_and_fallback(self, mock_tts_model):
        mock_instance = MagicMock()
        mock_tts_model.load_model.return_value = mock_instance
        mock_instance.get_state_for_audio_prompt.side_effect = lambda x: f"state_{x}"
        
        mock_voice_manager = MagicMock()
        mock_voice_manager.get_asset_for_profile.return_value = MagicMock(asset_id="mock_asset", model_path="mock_path")
        backend = PocketBackend(self.config, mock_voice_manager)
        backend.initialize()
        
        state = backend._load_voice("FEMALE_1")
        self.assertEqual(state, "state_alba")
        
        state2 = backend._load_voice("UNKNOWN_VOICE")
        self.assertEqual(state2, "state_alba")
        
        state3 = backend._load_voice("marius")
        self.assertEqual(state3, "state_alba")

    @patch('tts.backends.pocket_backend.TTSModel')
    def test_graceful_degradation(self, mock_tts_model):
        mock_voice_manager = MagicMock()
        mock_voice_manager.get_asset_for_profile.return_value = MagicMock(asset_id="mock_asset", model_path="mock_path")
        backend = PocketBackend(self.config, mock_voice_manager)
        
        tokens = [
            TTSToken(text="Hello", original="Hello", metadata={
                "rendering": RenderingPolicy(speaking_rate=1.5, pitch_modifier=1.2)
            })
        ]
        req = SpeechRequest(
            tokens=tokens,
            raw_text="Hello",
            voice_profile=VoiceProfile(profile_name="FEMALE_1")
        )
        
        prepared = backend.prepare_request(req)
        
        self.assertEqual(prepared.payload["profile_name"], "FEMALE_1")
        self.assertEqual(prepared.payload["text"], "Hello")
        self.assertIn("dropped_capabilities", prepared.payload)
        
        dropped = prepared.payload["dropped_capabilities"]
        self.assertIn("speaking_rate", dropped)
        self.assertIn("pitch_modifier", dropped)

    @patch('tts.backends.pocket_backend.TTSModel')
    def test_synthesis_and_audio_result(self, mock_tts_model):
        mock_instance = MagicMock()
        mock_instance.sample_rate = 24000
        
        mock_audio = MagicMock()
        mock_audio.numpy.return_value = np.zeros(24000, dtype=np.float32)
        mock_instance.generate_audio.return_value = mock_audio
        
        mock_tts_model.load_model.return_value = mock_instance
        
        mock_voice_manager = MagicMock()
        mock_voice_manager.get_asset_for_profile.return_value = MagicMock(asset_id="mock_asset", model_path="mock_path")
        backend = PocketBackend(self.config, mock_voice_manager)
        backend.initialize()
        
        req = SpeechRequest(
            tokens=[TTSToken(text="Test", original="Test", metadata={"rendering": RenderingPolicy(speaking_rate=2.0)})],
            raw_text="Test",
            voice_profile=VoiceProfile(profile_name="MALE_1")
        )
        prepared = backend.prepare_request(req)
        
        result = backend.synthesize(prepared)
        
        self.assertEqual(result.duration, 1.0)
        self.assertEqual(result.sample_rate, 24000)
        self.assertEqual(result.backend_used, "pocket")
        self.assertIn("speaking_rate", result.metadata["dropped_capabilities"])

    @patch('tts.backends.pocket_backend.TTSModel')
    def test_streaming(self, mock_tts_model):
        mock_instance = MagicMock()
        mock_instance.sample_rate = 24000
        
        chunk1 = MagicMock(); chunk1.numpy.return_value = np.zeros(1000, dtype=np.float32)
        chunk2 = MagicMock(); chunk2.numpy.return_value = np.zeros(1000, dtype=np.float32)
        
        def mock_generator(*args, **kwargs):
            yield chunk1
            yield chunk2
            
        mock_instance.generate_audio_stream.side_effect = mock_generator
        mock_tts_model.load_model.return_value = mock_instance
        
        mock_voice_manager = MagicMock()
        mock_voice_manager.get_asset_for_profile.return_value = MagicMock(asset_id="mock_asset", model_path="mock_path")
        backend = PocketBackend(self.config, mock_voice_manager)
        backend.initialize()
        
        req = SpeechRequest(
            tokens=[TTSToken(text="Test stream", original="Test stream")],
            raw_text="Test stream",
            voice_profile=VoiceProfile(profile_name="FEMALE_1")
        )
        prepared = backend.prepare_request(req)
        
        chunks = list(backend.stream(prepared))
        
        self.assertEqual(len(chunks), 2)
        self.assertFalse(chunks[0].is_last)
        self.assertTrue(chunks[1].is_last)

    def test_shutdown_clears_resources(self):
        mock_voice_manager = MagicMock()
        backend = PocketBackend(self.config, mock_voice_manager)
        backend.model = "SomeModel"
        backend.voice_states["test"] = "state"
        backend.state = BackendState.READY
        
        backend.shutdown()
        
        self.assertIsNone(backend.model)
        self.assertEqual(len(backend.voice_states), 0)
        self.assertEqual(backend.state, BackendState.UNAVAILABLE)

if __name__ == '__main__':
    unittest.main()
