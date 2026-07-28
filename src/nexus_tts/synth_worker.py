import threading
import queue
import logging
import io
import wave
import numpy as np
from typing import Optional
from nexus_tts.types import AudioChunk
from nexus_tts.config import TTSConfig
from nexus_tts.adapters.registry import BackendRegistry
from nexus_tts.adapters.types import SpeechRequest

from nexus_tts.voice.manager import VoiceManager
from nexus_tts.processors.pipeline import ProcessorPipeline
from nexus_tts.benchmarks.tracker import BenchmarkTracker

class SynthesisWorker:
    """
    Worker Thread: Consumes text -> Produces audio.
    Handling backend routing, caching, and numpy conversion.
    """
    def __init__(self, config: TTSConfig, voice_manager: VoiceManager, player_queue_func):
        self.config = config
        self.logger = logging.getLogger("TTS.Worker")
        
        # Queues
        self.text_queue = queue.Queue(maxsize=config.synthesis_queue_size)
        self.player_enqueue = player_queue_func
        
        # Resources
        # BackendRegistry is loaded globally or passed in, but for now we create it here
        from nexus_tts.adapters.registry import BackendRegistry
        from nexus_tts.backends.pocket_backend import PocketBackend
        self.registry = BackendRegistry()
        self.registry.register(PocketBackend(config, voice_manager), is_primary=True)
        # Note: Backends are now lazily initialized in select_best_adapter
        
        # Audio Processing & Benchmarking
        self.processor_pipeline = ProcessorPipeline(self.config)
        self.benchmark_tracker = BenchmarkTracker(self.config)
        
        # State
        self.running = False
        self.thread: Optional[threading.Thread] = None

    def start(self):
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._work_loop, daemon=True, name="TTS-Synth")
            self.thread.start()

    def stop(self):
        self.running = False
        if self.thread:
            self.text_queue.put(None)
            self.thread.join(timeout=2.0)

    def enqueue_request(self, request: SpeechRequest):
        self.text_queue.put(request)

    def wait(self):
        self.text_queue.join()

    def _wav_bytes_to_float32(self, wav_bytes: bytes) -> np.ndarray:
        """
        Convert Audio bytes (MP3/WAV) to float32 numpy array.
        Uses soundfile for robust decoding of various formats.
        """
        try:
            import soundfile as sf
            
            with io.BytesIO(wav_bytes) as bio:
                # soundfile.read returns (data, samplerate)
                # data is float64 by default, cast to float32
                data, samplerate = sf.read(bio, dtype='float32', always_2d=False) # channels handled by data shape
                
                if len(data.shape) > 1 and data.shape[1] > 1:
                    data = np.mean(data, axis=1)

            data = data.astype(np.float32)

            # Resample if needed
            if samplerate != self.config.sample_rate:
                # Basic linear interpolation for resampling
                duration = len(data) / samplerate
                target_len = int(duration * self.config.sample_rate)
                
                # Create time mappings
                old_indices = np.arange(len(data))
                new_indices = np.linspace(0, len(data) - 1, target_len)
                
                # Interpolate
                data = np.interp(new_indices, old_indices, data).astype(np.float32)

            return data
        except Exception as e:
            self.logger.error(f"Audio conversion failed: {e}")
            return np.array([], dtype=np.float32)

    def _work_loop(self):
        self.logger.info("Synthesis Worker Started.")
        
        while self.running:
            try:
                request = self.text_queue.get(timeout=0.5)
            except queue.Empty:
                continue

            if request is None:
                self.text_queue.task_done()
                break

            # Process request
            self.benchmark_tracker.start_request()
            try:
                # Fallback backend capability search - right now we just ask for a generic backend
                from nexus_tts.adapters.types import BackendCapability
                backend = self.registry.select_best_adapter()
                self.logger.debug(f"Synthesizing on {backend.name}: '{request.raw_text}'")
                
                # Call Backend (Blocking vs Streaming)
                try:
                    prepared = backend.prepare_request(request)
                    self.benchmark_tracker.start_synthesis()
                    
                    if request.streaming_requested and backend.supports(BackendCapability.STREAMING):
                        for chunk in backend.stream(prepared):
                            self.benchmark_tracker.record_first_audio()
                            
                            self.benchmark_tracker.start_processor()
                            chunk = self.processor_pipeline.process(chunk, request.metadata)
                            self.benchmark_tracker.stop_processor()
                            
                            self.player_enqueue(chunk)
                    else:
                        result = backend.synthesize(prepared)
                        self.benchmark_tracker.record_first_audio()
                        
                        # Convert to Numpy
                        # AudioResult from adapter already returns numpy array float32
                        audio_np = result.audio_data
                        
                        if len(audio_np) > 0:
                             chunk = AudioChunk(
                                 audio=audio_np,
                                 sample_rate=result.sample_rate,
                                 text=request.raw_text
                             )
                             
                             self.benchmark_tracker.start_processor()
                             chunk = self.processor_pipeline.process(chunk, request.metadata)
                             self.benchmark_tracker.stop_processor()
                             
                             self.player_enqueue(chunk)
                    
                except Exception as e:
                    self.logger.error(f"Synthesis failed on {backend.name}: {e}")
                    self.registry.report_failure(backend.name)
                    # Retry logic could go here (re-enqueue), but for now we skip to avoid loop
                
            finally:
                self.benchmark_tracker.finish_request(backend.name if 'backend' in locals() else "unknown")
                self.text_queue.task_done()
                
        self.logger.info("Synthesis Worker Stopped.")
