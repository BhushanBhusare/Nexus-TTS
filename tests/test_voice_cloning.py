import unittest
import os
import shutil
import threading
from unittest.mock import MagicMock
from nexus_tts.config import TTSConfig
from nexus_tts.voice.manager import VoiceManager
from nexus_tts.backends.pocket_backend import PocketBackend
from nexus_tts.adapters.types import SpeechRequest, VoiceProfile, PreparedSpeech
from nexus_tts.types import TTSToken

class TestVoiceCloning(unittest.TestCase):
    def setUp(self):
        self.config = TTSConfig()
        # Mock paths for testing
        self.test_assets_dir = "tests/mock_assets/voices"
        self.test_cache_dir = "tests/mock_cache"
        
        self.config.voice_dir = self.test_assets_dir
        self.config.pocket_cache_dir = self.test_cache_dir
        
        if os.path.exists(self.test_cache_dir):
            shutil.rmtree(self.test_cache_dir)
        os.makedirs(self.test_cache_dir, exist_ok=True)
        
        if os.path.exists(self.test_assets_dir):
            shutil.rmtree(self.test_assets_dir)
        os.makedirs(self.test_assets_dir, exist_ok=True)
        
        # Copy a real WAV from assets to test dir
        real_wav = "src/nexus_tts/assets/voices/voice_jarvis.wav"
        if os.path.exists(real_wav):
            shutil.copy(real_wav, os.path.join(self.test_assets_dir, "test_jarvis.wav"))
            
        self.voice_manager = VoiceManager(self.config)
        self.voice_manager.initialize()
        
        self.backend = PocketBackend(self.config, self.voice_manager)

    def tearDown(self):
        if os.path.exists(self.test_cache_dir):
            shutil.rmtree(self.test_cache_dir)
        if os.path.exists(self.test_assets_dir):
            shutil.rmtree(self.test_assets_dir)
        self.backend.shutdown()

    def test_cache_generation_and_loading(self):
        """Test that first run generates cache and second run loads it."""
        # Initialize Backend
        self.backend.initialize()
        
        # We need pocket-tts for this test, if it's not available, skip
        if self.backend.model is None:
            self.skipTest("Pocket TTS not available in environment.")
            
        # Create a mock request for 'test_jarvis'
        profile = VoiceProfile(profile_name="test_jarvis")
        # Ensure VoiceManager knows about it mapping
        self.voice_manager._profiles_to_assets["test_jarvis"] = "test_jarvis"
        
        req = PreparedSpeech(
            backend_name="pocket",
            payload={"text": "Test.", "profile_name": "test_jarvis", "dropped_capabilities": []},
            estimated_duration=None
        )
        
        # First Synthesis (Generates Cache)
        result1 = self.backend.synthesize(req)
        self.assertIsNotNone(result1)
        
        cache_file = os.path.join(self.test_cache_dir, "test_jarvis.safetensors")
        self.assertTrue(os.path.exists(cache_file), "Cache file was not generated.")
        
        # Clear backend state to force reload
        self.backend.voice_states.clear()
        
        # Second Synthesis (Loads Cache)
        result2 = self.backend.synthesize(req)
        self.assertIsNotNone(result2)

    def test_missing_voice_fallback(self):
        """Test fallback behavior when voice is completely missing."""
        self.backend.initialize()
        if self.backend.model is None:
            self.skipTest("Pocket TTS not available in environment.")
            
        profile = VoiceProfile(profile_name="nonexistent_voice")
        req = PreparedSpeech(
            backend_name="pocket",
            payload={"text": "Test.", "profile_name": "nonexistent_voice", "dropped_capabilities": []},
            estimated_duration=None
        )
        
        # Synthesis should still succeed via fallback (Alba)
        result = self.backend.synthesize(req)
        self.assertIsNotNone(result)

    def test_thread_safety_cache_load(self):
        """Verify multiple threads can request the same cloning operation safely."""
        self.backend.initialize()
        if self.backend.model is None:
            self.skipTest("Pocket TTS not available in environment.")
            
        self.voice_manager._profiles_to_assets["test_jarvis"] = "test_jarvis"
        req = PreparedSpeech(
            backend_name="pocket",
            payload={"text": "Thread safety.", "profile_name": "test_jarvis", "dropped_capabilities": []},
            estimated_duration=None
        )
        
        results = []
        errors = []
        
        def synth_worker():
            try:
                res = self.backend.synthesize(req)
                results.append(res)
            except Exception as e:
                errors.append(e)
                
        t1 = threading.Thread(target=synth_worker)
        t2 = threading.Thread(target=synth_worker)
        
        t1.start()
        t2.start()
        t1.join()
        t2.join()
        
        self.assertEqual(len(errors), 0, f"Thread safety errors: {errors}")
        self.assertEqual(len(results), 2, "Not all threads successfully synthesized.")

if __name__ == "__main__":
    unittest.main()
