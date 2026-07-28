import os
import hashlib
import logging
from typing import Optional
from .config import TTSConfig

class CacheManager:
    """
    Handles audio caching.
    Key includes text and ALL voice parameters to ensure uniqueness.
    """
    def __init__(self, config: TTSConfig):
        self.config = config
        self.logger = logging.getLogger("TTS.Cache")

    def get_key(self, text: str) -> str:
        """Generate MD5 hash based on text + config."""
        # Include all relevant params in hash
        poly_key = (
            f"{text}|"
            f"{self.config.edge_voice}|"
            f"{self.config.edge_pitch}|"
            f"{self.config.edge_rate}|"
            f"{self.config.system_voice_id}"
        )
        return hashlib.md5(poly_key.encode('utf-8')).hexdigest()

    def get_cache_path(self, text: str) -> str:
        hash_key = self.get_key(text)
        return os.path.join(self.config.cache_dir, f"{hash_key}.wav")

    def get(self, text: str) -> Optional[str]:
        if not self.config.enable_cache:
            return None
            
        path = self.get_cache_path(text)
        if os.path.exists(path):
            self.logger.debug(f"Cache hit: {path}")
            return path
        return None
