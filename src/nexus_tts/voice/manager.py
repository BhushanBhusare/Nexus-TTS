from dataclasses import dataclass, field
from typing import Dict, Any, Optional
import importlib.resources
import threading
import json
import os
import logging
from nexus_tts.config import TTSConfig

@dataclass(frozen=True)
class VoiceAsset:
    """Strongly typed abstraction for WHAT physical voice is used."""
    asset_id: str
    backend_id: str
    model_path: str
    language: str = "en"
    sample_rate: int = 24000
    version: str = "1.0"
    metadata: Dict[str, Any] = field(default_factory=dict)

class VoiceManager:
    """
    Service responsible for voice discovery, validation, and caching.
    """
    def __init__(self, config: TTSConfig):
        self.config = config
        self.logger = logging.getLogger("VoiceManager")
        self._assets: Dict[str, VoiceAsset] = {}
        self._profiles_to_assets: Dict[str, str] = {}
        self._lock = threading.Lock()
        self._initialized = False

    def initialize(self):
        with self._lock:
            if self._initialized:
                return
            
            # Scan directories in order of precedence:
            # 1. Package resources (bundled assets)
            # 2. Configured voice_dir (legacy)
            # 3. Configured voice_dirs (list)
            
            directories_to_scan = []
            
            # 1. Package bundled assets via importlib.resources
            try:
                bundled_assets_path = str(importlib.resources.files("nexus_tts").joinpath("assets/voices"))
                if os.path.exists(bundled_assets_path):
                    directories_to_scan.append(bundled_assets_path)
            except Exception as e:
                self.logger.warning(f"Could not resolve bundled assets path: {e}")
            
            # 2. Legacy voice_dir
            if self.config.voice_dir and os.path.exists(self.config.voice_dir):
                directories_to_scan.append(self.config.voice_dir)
                
            # 3. Multiple voice_dirs
            if self.config.voice_dirs:
                for v_dir in self.config.voice_dirs:
                    if os.path.exists(v_dir):
                        directories_to_scan.append(v_dir)
            
            # Remove duplicates while preserving order
            seen_dirs = set()
            unique_dirs_to_scan = []
            for d in directories_to_scan:
                d_norm = os.path.normpath(d)
                if d_norm not in seen_dirs:
                    seen_dirs.add(d_norm)
                    unique_dirs_to_scan.append(d_norm)
            
            # Scan directory for assets
            for voice_dir in unique_dirs_to_scan:
                for filename in os.listdir(voice_dir):
                    if filename.endswith(".wav") or filename.endswith(".safetensors"):
                        asset_id = os.path.splitext(filename)[0]
                        # Later directories will overwrite earlier ones (user > package)
                        self._assets[asset_id] = VoiceAsset(
                            asset_id=asset_id,
                            backend_id="pocket",
                            model_path=os.path.join(voice_dir, filename),
                            language="en",
                            sample_rate=self.config.sample_rate,
                            version="1.0"
                        )

            # Map default Pocket voices for backwards compatibility and tests
            for profile_name, asset_id in self.config.pocket_voices.items():
                self._profiles_to_assets[profile_name] = asset_id
                
                # If asset wasn't found during scan, mock it as a fallback
                if asset_id not in self._assets:
                    fallback_dir = unique_dirs_to_scan[-1] if unique_dirs_to_scan else "."
                    self._assets[asset_id] = VoiceAsset(
                        asset_id=asset_id,
                        backend_id="pocket",
                        model_path=os.path.join(fallback_dir, f"{asset_id}.safetensors"),
                        language="en",
                        sample_rate=self.config.sample_rate,
                        version="1.0"
                    )
            
            self._initialized = True
            self.logger.info(f"Initialized VoiceManager. Discovered {len(self._assets)} assets.")

    def get_asset(self, asset_id: str) -> Optional[VoiceAsset]:
        self.initialize()
        with self._lock:
            return self._assets.get(asset_id)
            
    def get_asset_for_profile(self, profile_name: str) -> Optional[VoiceAsset]:
        self.initialize()
        with self._lock:
            # 1. Resolve explicit mapping (e.g. config.pocket_voices)
            asset_id = self._profiles_to_assets.get(profile_name)
            
            # 2. Native resolution: If profile_name matches an auto-discovered asset ID exactly
            if not asset_id and profile_name in self._assets:
                asset_id = profile_name
                
            # 3. Fallback to default
            if not asset_id:
                asset_id = self._profiles_to_assets.get(self.config.default_voice_profile)
                if not asset_id:
                    # Fallback to the first available asset if completely unmatched
                    if self._assets:
                        asset_id = next(iter(self._assets.values())).asset_id
                        
            if asset_id:
                return self._assets.get(asset_id)
            return None
