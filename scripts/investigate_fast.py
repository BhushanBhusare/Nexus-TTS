import sys
import os
import time
import threading
import logging
from queue import Queue
import numpy as np

# Add src to pythonpath so we can import nexus_tts
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from nexus_tts.chunker import TextChunker
from nexus_tts.pipeline import TTSPipeline
from nexus_tts.synth_worker import SynthesisWorker
from nexus_tts.audio_player import AudioPlayer
from nexus_tts.config import TTSConfig
from nexus_tts.engine import TTSEngine
from nexus_tts.adapters.registry import BackendRegistry
from nexus_tts.adapters.types import SpeechRequest, VoiceProfile, PreparedSpeech, AudioResult, BackendCapability
from nexus_tts.backends.mock_backend import MockBackend

# Patch MockBackend to simulate synthesis time based on chunk length
class ProfiledMockBackend(MockBackend):
    def synthesize(self, request: PreparedSpeech) -> AudioResult:
        text = request.payload["text"]
        word_count = len(text.split())
        
        # Simulate 1.2s synthesis time
        time.sleep(1.2)
        
        # Audio length (simulate 250ms per word playback)
        duration = word_count * 0.25
        num_samples = int(duration * 24000)
        audio_data = np.zeros(num_samples, dtype=np.float32)
        
        return AudioResult(
            audio_data=audio_data,
            sample_rate=24000,
            channels=1,
            duration=duration,
            backend_used=self.name
        )
        
class MockAudioPlayer:
    def __init__(self):
        self.play_starts = []
        self.play_ends = []
        self.words = []
        self.running = False
        self.queue = Queue()
        
    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._play_loop)
        self.thread.start()
        
    def stop(self):
        self.running = False
        self.queue.put(None)
        self.thread.join()
        
    def wait(self):
        self.queue.join()
        
    def enqueue(self, chunk):
        self.queue.put(chunk)
        
    def _play_loop(self):
        while self.running:
            chunk = self.queue.get()
            if chunk is None:
                self.queue.task_done()
                break
            
            start_t = time.time()
            self.play_starts.append(start_t)
            
            # chunk.text is not always populated if it went through processor pipeline. Wait, chunk.text is raw_text.
            if hasattr(chunk, "text") and chunk.text:
                self.words.append(len(chunk.text.split()))
            else:
                self.words.append(0)
            
            duration = len(chunk.audio) / chunk.sample_rate
            time.sleep(duration) # Mock block playback
            
            end_t = time.time()
            self.play_ends.append(end_t)
            
            self.queue.task_done()

def main():
    text = "The morning sun gently filtered through the large window, casting a warm glow across the quiet room. On the wooden desk, a steaming cup of freshly brewed coffee sat right next to an open notebook filled with handwritten ideas. Outside, birds chirped softly from the branches of a tall oak tree, welcoming the start of a brand new day. It was the perfect moment to pause, breathe deeply, and focus on the tasks ahead."

    print("--- Chunker Analysis ---")
    chunker = TextChunker()
    chunks = chunker.split(text)
    
    for i, chunk in enumerate(chunks):
        print(f"Chunk {i}: {len(chunk.split())} words - '{chunk}'")
        
    print("\n--- Pipeline Trace ---")
    
    config = TTSConfig()
    
    from nexus_tts.voice.manager import VoiceManager
    voice_manager = VoiceManager(config)
    
    engine = TTSEngine(config)
    
    # Patch components
    engine.player.stop() # Stop the real one
    trace_player = MockAudioPlayer()
    engine.player = trace_player
    engine.worker.player_enqueue = trace_player.enqueue
    trace_player.start()
    
    # Replace pocket backend with ProfiledMockBackend
    engine.worker.registry = BackendRegistry()
    engine.worker.registry.register(ProfiledMockBackend(config), is_primary=True)
    
    q_sizes = []
    stop_polling = False
    
    def poll_queue():
        while not stop_polling:
            q_sizes.append(engine.worker.text_queue.qsize()) # checking input queue? No, we want player queue!
            time.sleep(0.01)
            
    # wait, the player queue is trace_player.queue
    p_q_sizes = []
    def poll_player_queue():
        while not stop_polling:
            p_q_sizes.append(trace_player.queue.qsize())
            time.sleep(0.01)
            
    poller = threading.Thread(target=poll_player_queue)
    poller.start()
    
    start_time = time.time()
    
    # Simulate user call
    engine.speak(text, blocking=True)
    
    stop_polling = True
    poller.join()
    
    end_time = time.time()
    
    print("\n--- Results ---")
    print(f"Total time: {end_time - start_time:.3f}s")
    print(f"Total plays: {len(trace_player.play_starts)}")
    
    for i in range(len(trace_player.play_starts)):
        start_p = trace_player.play_starts[i] - start_time
        end_p = trace_player.play_ends[i] - start_time
        duration = end_p - start_p
        gap = 0
        if i > 0:
            gap = trace_player.play_starts[i] - trace_player.play_ends[i-1]
        
        words = trace_player.words[i]
        print(f"Play {i} ({words} words): Start {start_p:.3f}s, End {end_p:.3f}s (Duration {duration:.3f}s) | Gap from prev: {gap:.3f}s")
        
    print(f"\nPlayer Queue Occupancy (max): {max(p_q_sizes) if p_q_sizes else 0}")
    
    # Analyze if it ran empty
    first_non_zero = next((i for i, x in enumerate(p_q_sizes) if x > 0), -1)
    if first_non_zero != -1:
        empty_counts = p_q_sizes[first_non_zero:].count(0)
        print(f"Player queue was empty during playback {empty_counts} times.")
        
    engine.shutdown()

if __name__ == '__main__':
    main()
