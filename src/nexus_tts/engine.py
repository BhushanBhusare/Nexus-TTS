from typing import Optional, Generator, Union
import logging
import time

from .config import TTSConfig
from .types import TTSResult
from .chunker import TextChunker
from .audio_player import AudioPlayer
from .synth_worker import SynthesisWorker
from .pipeline import TTSPipeline
from .voice.manager import VoiceManager

class TTSEngine:
    """
    Main TTS Facade.
    Manages Streaming Pipeline: Chunker -> Worker -> Player
    """
    
    def __init__(self, config: Optional[TTSConfig] = None):
        logging.basicConfig(level=logging.INFO, format='%(levelname)s:%(name)s:%(message)s')
        # Suppress noisy comtypes/DLL logs from pyttsx3
        logging.getLogger("comtypes").setLevel(logging.WARNING)
        logging.getLogger("asyncio").setLevel(logging.WARNING)
        
        self.logger = logging.getLogger("NexusTTS")
        self.config = config or TTSConfig()
        
        # Components
        self.chunker = TextChunker()
        self.pipeline = TTSPipeline(debug=self.config.debug_pipeline)
        self.player = AudioPlayer(self.config)
        
        # Discover and Map Voices
        self.voice_manager = VoiceManager(self.config)
        # VoiceManager is now lazily initialized
        
        self.worker = SynthesisWorker(self.config, self.voice_manager, self.player.enqueue)
        
        # Start Threads
        self.worker.start()
        self.player.start()
        
        self.logger.info(f"Engine Initialized. Mode: {self.config.backend_priority}")

    def speak(self, text: str, profile_name: Optional[str] = None, blocking: bool = True):
        """
        Synthesize plain text.
        profile_name: The voice to use (defaults to config.default_voice_profile).
        blocking=True: Wait until audio finishes playing.
        blocking=False: Returns immediately (Fire & Forget).
        """
        # Chunk text first to match stream behavior
        chunks = self.chunker.split(text)
        
        from nexus_tts.adapters.types import SpeechRequest, VoiceProfile
        active_profile = profile_name or self.config.default_voice_profile
        default_voice = VoiceProfile(profile_name=active_profile)
        
        # Enqueue chunks
        for chunk in chunks:
            import re
            try:
                tokens = self.pipeline.process_tokens(chunk)
                # Fallback string for basic backends/logging
                formatted_chunk = self.pipeline.process(chunk)
            except Exception as e:
                self.logger.error(f"Pipeline crashed during speak(): {e}")
                formatted_chunk = re.sub(r'[^\w\s\.,!\?\'-]', '', chunk)
                from nexus_tts.types import TTSToken
                tokens = [TTSToken(text=formatted_chunk, original=chunk)]
                
            req = SpeechRequest(
                tokens=tokens,
                raw_text=formatted_chunk,
                voice_profile=default_voice,
                streaming_requested=False
            )
            self.worker.enqueue_request(req)
            
        if blocking:
            self.wait()

    def stream(self, text_generator, profile_name: Optional[str] = None):
        """
        Stream text from a generator (e.g. LLM output).
        profile_name: The voice to use (defaults to config.default_voice_profile).
        """
        from nexus_tts.adapters.types import SpeechRequest, VoiceProfile
        active_profile = profile_name or self.config.default_voice_profile
        default_voice = VoiceProfile(profile_name=active_profile)
        
        for chunk in self.chunker.stream_split(text_generator):
            import re
            try:
                tokens = self.pipeline.process_tokens(chunk)
                formatted_chunk = self.pipeline.process(chunk)
            except Exception as e:
                self.logger.error(f"Pipeline crashed during stream(): {e}")
                formatted_chunk = re.sub(r'[^\w\s\.,!\?\'-]', '', chunk)
                from nexus_tts.types import TTSToken
                tokens = [TTSToken(text=formatted_chunk, original=chunk)]
            
            req = SpeechRequest(
                tokens=tokens,
                raw_text=formatted_chunk,
                voice_profile=default_voice,
                streaming_requested=True
            )
            self.worker.enqueue_request(req)
            
    def wait(self):
        """Block until all text is synthesized and played."""
        self.worker.wait() # Wait for synth to finish
        self.player.wait() # Wait for playback to finish

    def shutdown(self):
        """Graceful shutdown."""
        self.worker.stop()
        self.player.stop()
