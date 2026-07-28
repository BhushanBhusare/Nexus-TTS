import threading
import queue
import logging
import sounddevice as sd
import numpy as np
import time
from typing import Optional
from nexus_tts.types import AudioChunk
from nexus_tts.config import TTSConfig

class AudioPlayer:
    """
    Consumer Thread: Plays audio chunks from the queue.
    Uses sounddevice for low-latency raw streams.
    """
    
    def __init__(self, config: TTSConfig):
        self.config = config
        self.logger = logging.getLogger("TTS.Player")
        self.queue = queue.Queue(maxsize=config.playback_queue_size)
        self.running = False
        self.thread: Optional[threading.Thread] = None
        self._playback_finished = threading.Event()
        self._stream = None

    def start(self):
        if not self.running:
            self.running = True
            self._playback_finished.clear()
            self.thread = threading.Thread(target=self._play_loop, daemon=True, name="TTS-Player")
            self.thread.start()

    def stop(self):
        self.running = False
        if self.thread and self.thread.is_alive():
            self.queue.put(None) # Sentinel
            self.thread.join(timeout=2.0)
    
    def enqueue(self, chunk: AudioChunk):
        """Add audio data to playback queue."""
        if not self.running:
             self.logger.warning("Player not running, discarding chunk.")
             return
        self.queue.put(chunk)

    def wait(self):
        """Block until queue is empty and playback finished."""
        self.queue.join()
        # Wait for the last buffer to drain physically would be complex with sounddevice blocking
        # but queue.join() is usually sufficient for logic flow.
        
    def _play_loop(self):
        self.logger.info("Audio Player Started.")
        
        # Open Stream (Default config)
        # 1 Channel, Float32 expected by us
        try:
            self._stream = sd.OutputStream(
                samplerate=self.config.sample_rate,
                channels=1,
                dtype='float32',
                latency='low' # Request low latency
            )
            self._stream.start()
        except Exception as e:
            self.logger.error(f"Failed to open audio device: {e}")
            return

        while self.running:
            try:
                chunk = self.queue.get(timeout=0.5)
            except queue.Empty:
                continue

            if chunk is None:
                self.queue.task_done()
                break # Shutdown signal

            try:
                if len(chunk.audio) > 0:
                     # Blocking write to sound card
                     self._stream.write(chunk.audio)
            except Exception as e:
                self.logger.error(f"Playback error: {e}")
            finally:
                self.queue.task_done()
                
        if self._stream:
            self._stream.stop()
            self._stream.close()
        
        self.logger.info("Audio Player Stopped.")
