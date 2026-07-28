import unittest
from nexus_tts.config import TTSConfig
from nexus_tts.voice.manager import VoiceManager

class TestVoiceManager(unittest.TestCase):
    def setUp(self):
        self.config = TTSConfig()
        self.config.pocket_voices = {"MALE_1": "marius", "FEMALE_1": "alba"}
        self.config.default_voice_profile = "FEMALE_1"
        self.manager = VoiceManager(self.config)

    def test_initialization_discovers_assets(self):
        self.manager.initialize()
        
        # Test mapped profiles are translated to asset IDs
        self.assertIn("MALE_1", self.manager._profiles_to_assets)
        self.assertIn("FEMALE_1", self.manager._profiles_to_assets)
        
        # Test assets are created
        self.assertIn("marius", self.manager._assets)
        self.assertIn("alba", self.manager._assets)

    def test_get_asset_for_profile(self):
        self.manager.initialize()
        
        asset = self.manager.get_asset_for_profile("MALE_1")
        self.assertIsNotNone(asset)
        self.assertEqual(asset.asset_id, "marius")
        
        asset2 = self.manager.get_asset_for_profile("FEMALE_1")
        self.assertIsNotNone(asset2)
        self.assertEqual(asset2.asset_id, "alba")

    def test_fallback_to_default_profile(self):
        self.manager.initialize()
        
        # An unknown profile should fallback to the default voice profile
        asset = self.manager.get_asset_for_profile("UNKNOWN_PROFILE")
        self.assertIsNotNone(asset)
        self.assertEqual(asset.asset_id, "alba") # Since default is FEMALE_1 -> alba

if __name__ == '__main__':
    unittest.main()
