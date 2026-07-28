import os
import logging
import threading
import numpy as np
from typing import Optional, Generator
from nexus_tts.adapters.base import BaseBackendAdapter
from nexus_tts.adapters.types import SpeechRequest, PreparedSpeech, AudioResult, BackendCapability, BackendState
from nexus_tts.types import AudioChunk
from nexus_tts.config import TTSConfig

# pocket_tts and torch will be imported lazily inside initialize()
TTSModel = None
export_model_state = None
torch = None

from nexus_tts.voice.manager import VoiceManager

class PocketBackend(BaseBackendAdapter):
    """
    Pocket TTS Backend for generating high-quality cloned voices.
    Refactored for Phase 7 Production Adapter Framework.
    """
    def __init__(self, config: TTSConfig, voice_manager: VoiceManager):
        super().__init__(config)
        self.logger = logging.getLogger("TTS.Pocket")
        self.voice_manager = voice_manager
        self.model = None
        self.voice_states = {}  # Cache of loaded voice states
        self._sample_rate = config.sample_rate
        self.lock = threading.Lock()

    @property
    def name(self) -> str:
        return "pocket"

    def initialize(self):
        """Load the Pocket TTS model in a thread-safe manner."""
        with self.lock:
            if self.model is not None:
                self.logger.info("Pocket TTS model is already initialized.")
                return

            self.logger.info("Loading Pocket TTS model...")
            try:
                global TTSModel, export_model_state, torch
                if TTSModel is None:
                    from pocket_tts import TTSModel, export_model_state
                if torch is None:
                    import torch
                    
                self.model = TTSModel.load_model()
                self._sample_rate = self.model.sample_rate
                self.config.sample_rate = self._sample_rate # Update config
                self.logger.info(f"Model loaded successfully (Sample rate: {self._sample_rate} Hz)")
                self.state = BackendState.READY
            except ImportError:
                self.logger.error("pocket-tts or torch package not found.")
                self.state = BackendState.FAILED
                raise RuntimeError("Pocket TTS dependencies missing.")
            except Exception as e:
                self.logger.error(f"Error loading model: {e}")
                self.state = BackendState.FAILED
                raise RuntimeError(f"Pocket TTS model loading failed: {e}")

    def _load_voice(self, profile_name: str) -> dict:
        """Lazily load and cache voice embeddings dynamically."""
        asset = self.voice_manager.get_asset_for_profile(profile_name)
        if not asset:
            self.logger.warning(f"Voice profile '{profile_name}' not resolved to any asset. Failing back to 'alba'.")
            return self.model.get_state_for_audio_prompt('alba')
            
        asset_id = asset.asset_id
        
        cache_dir = getattr(self.config, 'pocket_cache_dir', None)
        
        # 1. Configured Cache Directory
        if cache_dir:
            resolved_cache_dir = cache_dir
        # 2. Environment Variable
        elif os.environ.get("NEXUS_TTS_CACHE_DIR"):
            resolved_cache_dir = os.path.join(os.environ.get("NEXUS_TTS_CACHE_DIR"), "voice_cache")
        # 3. OS AppData (User Home)
        else:
            home_dir = os.path.expanduser("~")
            resolved_cache_dir = os.path.join(home_dir, ".nexus_tts", "voice_cache")
            
            # 4. Local Fallback if AppData is not writable
            try:
                os.makedirs(resolved_cache_dir, exist_ok=True)
            except OSError:
                resolved_cache_dir = os.path.join(os.getcwd(), "voice_cache")

        if not os.path.exists(resolved_cache_dir):
            os.makedirs(resolved_cache_dir, exist_ok=True)
            
        voice_file = asset.model_path
        voice_name = os.path.splitext(os.path.basename(voice_file))[0]
        cache_file = os.path.join(resolved_cache_dir, f"{voice_name}.safetensors")
        force_reload = getattr(self.config, 'pocket_force_reload_voice', False)

        # Return from memory ONLY if the disk cache actually exists (or it's a built-in voice)
        is_built_in = voice_file in ['alba', 'marius', 'javert', 'jean', 'fantine', 'cosette', 'eponine', 'azelma'] or asset_id in ['alba', 'marius', 'javert', 'jean', 'fantine', 'cosette', 'eponine', 'azelma']
        
        if asset_id in self.voice_states and not force_reload:
            if is_built_in or os.path.exists(cache_file):
                return self.voice_states[asset_id]

        if force_reload or not os.path.exists(cache_file):
            if not os.path.exists(voice_file):
                # Check if it's a built-in voice
                built_in_voices = ['alba', 'marius', 'javert', 'jean', 'fantine', 'cosette', 'eponine', 'azelma']
                if voice_file in built_in_voices or asset_id in built_in_voices:
                    target_voice = voice_file if voice_file in built_in_voices else asset_id
                    self.logger.info(f"Using built-in voice: {target_voice}")
                    state = self.model.get_state_for_audio_prompt(target_voice)
                    self.voice_states[asset_id] = state
                    return state
                else:
                    self.logger.error(f"Voice file not found at {voice_file}")
                    # Fallback to default
                    self.logger.warning(f"Falling back to built-in voice 'alba'.")
                    state = self.model.get_state_for_audio_prompt('alba')
                    self.voice_states[asset_id] = state
                    return state
                
            self.logger.info(f"Processing and caching voice from {voice_file}")
            
            try:
                state = self.model.get_state_for_audio_prompt(voice_file)
                if export_model_state:
                    export_model_state(state, cache_file)
                self.logger.info(f"Voice cached to {cache_file}")
                self.voice_states[asset_id] = state
                return state
            except Exception as e:
                self.logger.warning(f"Voice cloning failed for {voice_file}: {e}. Falling back to 'alba'.")
                state = self.model.get_state_for_audio_prompt('alba')
                self.voice_states[asset_id] = state
                return state
        else:
            self.logger.info(f"Loading voice from cache {cache_file}")
            state = self.model.get_state_for_audio_prompt(cache_file)
            self.voice_states[asset_id] = state
            return state

    def supports(self, capability: BackendCapability) -> bool:
        """Pocket TTS supports Voice Switching and Streaming."""
        supported = {
            BackendCapability.VOICE_SWITCHING: True,
            BackendCapability.STREAMING: True,
            BackendCapability.SSML: False,
            BackendCapability.SPEAKING_RATE: False,
            BackendCapability.PITCH_CONTROL: False,
            BackendCapability.EMPHASIS: False,
            BackendCapability.CUSTOM_PRONUNCIATION: False
        }
        return supported.get(capability, False)

    def prepare_request(self, request: SpeechRequest) -> PreparedSpeech:
        """
        Translates SpeechRequest to PreparedSpeech.
        Handles Graceful Degradation for RenderingPolicy features.
        """
        text_to_synthesize = request.raw_text
        profile_name = request.voice_profile.profile_name
        
        dropped_capabilities = set()
        
        for token in request.tokens:
            if "rendering" in token.metadata:
                policy = token.metadata["rendering"]
                # Detect unsupported rendering policies
                if policy.speaking_rate != 1.0:
                    dropped_capabilities.add("speaking_rate")
                if policy.pitch_modifier != 1.0:
                    dropped_capabilities.add("pitch_modifier")
                if getattr(policy, "emphasis", None) and policy.emphasis.name != "NONE":
                    dropped_capabilities.add("emphasis")

        if dropped_capabilities:
            self.logger.debug(f"[Degradation] PocketBackend gracefully ignoring unsupported features: {dropped_capabilities}")
                    
        return PreparedSpeech(
            backend_name=self.name,
            payload={
                "text": text_to_synthesize,
                "profile_name": profile_name,
                "dropped_capabilities": list(dropped_capabilities)
            },
            estimated_duration=None
        )

    def synthesize(self, request: PreparedSpeech) -> AudioResult:
        """
        Full blocking synthesis returning strongly typed AudioResult.
        """
        if self.state != BackendState.READY or not self.model:
            raise RuntimeError("Pocket TTS model is not loaded or failed.")
            
        text = request.payload["text"]
        profile_name = request.payload["profile_name"]
        
        self.logger.debug(f"Pocket TTS synthesizing: {text} with profile {profile_name}")
        
        try:
            voice_state = self._load_voice(profile_name)
            audio = self.model.generate_audio(voice_state, text)
        except Exception as e:
            self.logger.error(f"Synthesis failed: {e}")
            self.state = BackendState.FAILED
            raise RuntimeError(f"Synthesis error: {e}")
        
        # Output float32 numpy array directly
        audio_np = audio.numpy()
        
        volume_factor = getattr(self.config, 'pocket_volume_factor', 1.0)
        if volume_factor != 1.0:
            audio_np = np.clip(audio_np * volume_factor, -1.0, 1.0)
            
        duration = len(audio_np) / self._sample_rate
            
        return AudioResult(
            audio_data=audio_np,
            sample_rate=self._sample_rate,
            channels=1,
            duration=duration,
            backend_used=self.name,
            metadata={"dropped_capabilities": request.payload.get("dropped_capabilities", [])}
        )

    def stream(self, request: PreparedSpeech) -> Generator[AudioChunk, None, None]:
        """Streaming synthesis using generator."""
        if self.state != BackendState.READY or not self.model:
            raise RuntimeError("Pocket TTS model is not loaded or failed.")

        text = request.payload["text"]
        profile_name = request.payload["profile_name"]
        
        self.logger.debug(f"Pocket TTS streaming synthesis: {text} with profile {profile_name}")
        
        try:
            voice_state = self._load_voice(profile_name)
            audio_stream = self.model.generate_audio_stream(voice_state, text)
            
            volume_factor = getattr(self.config, 'pocket_volume_factor', 1.0)
            
            # Since generate_audio_stream returns a generator of tensors, we can't trivially know the last one
            # until StopIteration. We keep the previous chunk and yield it when the next arrives.
            prev_chunk = None
            
            for tensor_chunk in audio_stream:
                chunk_np = tensor_chunk.numpy()
                if volume_factor != 1.0:
                    chunk_np = np.clip(chunk_np * volume_factor, -1.0, 1.0)
                
                if prev_chunk is not None:
                    yield AudioChunk(audio=prev_chunk, sample_rate=self._sample_rate, is_last=False)
                prev_chunk = chunk_np
            
            # The final chunk
            if prev_chunk is not None:
                yield AudioChunk(audio=prev_chunk, sample_rate=self._sample_rate, is_last=True)
            else:
                # Fallback if the stream was totally empty
                yield AudioChunk(audio=np.array([], dtype=np.float32), sample_rate=self._sample_rate, is_last=True)
                
        except Exception as e:
            self.logger.error(f"Streaming synthesis failed: {e}")
            self.state = BackendState.FAILED
            raise RuntimeError(f"Streaming synthesis error: {e}")

    def shutdown(self):
        """Thread-safe shutdown and cleanup."""
        with self.lock:
            self.model = None
            self.voice_states.clear()
            self.state = BackendState.UNAVAILABLE
            
            if torch is not None and torch.cuda.is_available():
                torch.cuda.empty_cache()
            self.logger.info("Pocket TTS backend shut down.")
