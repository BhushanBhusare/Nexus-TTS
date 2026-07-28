import time
import logging
from queue import Queue

from nexus_tts.chunker import TextChunker
from nexus_tts.pipeline import TTSPipeline
from nexus_tts.synth_worker import SynthesisWorker
from nexus_tts.audio_player import AudioPlayer
from nexus_tts.config import TTSConfig

# We will intercept the actual components to trace timings

class MockAudioPlayer:
    def __init__(self):
        self.play_starts = []
        self.play_ends = []
    
    def play(self, audio_data, sample_rate, block=True):
        self.play_starts.append(time.time())
        # mock actual playback duration based on length
        # Assuming audio_data is a numpy array (or similar length). 
        # But wait, audio_data from mock is just bytes? Let's check type.
        # we can just simulate 1 second of audio playback if we don't have real lengths
        # But wait, we want to see the actual synthesis timings from pocket backend!
        if hasattr(audio_data, "shape"):
            duration = audio_data.shape[0] / sample_rate
        else:
            duration = len(audio_data) / 2 / sample_rate # assuming 16bit mono
        
        time.sleep(duration)
        self.play_ends.append(time.time())

def main():
    text = "The morning sun gently filtered through the large window, casting a warm glow across the quiet room. On the wooden desk, a steaming cup of freshly brewed coffee sat right next to an open notebook filled with handwritten ideas. Outside, birds chirped softly from the branches of a tall oak tree, welcoming the start of a brand new day. It was the perfect moment to pause, breathe deeply, and focus on the tasks ahead."

    chunker = TextChunker()
    chunks = chunker.split(text)
    
    print(f"Total chunks: {len(chunks)}")
    for i, chunk in enumerate(chunks):
        print(f"Chunk {i}: '{chunk}' ({len(chunk.split())} words)")
        
    print("\n--- Running Pipeline Trace ---")
    
    # Actually instantiate the engine components to trace them
    from nexus_tts.engine import TTSEngine
    config = TTSConfig()
    engine = TTSEngine(config)
    
    # We want to patch the AudioPlayer inside the engine so we can trace when it plays
    original_player = engine.player
    trace_player = MockAudioPlayer()
    engine.player = trace_player
    
    # We will also trace the queue size over time by polling it in a separate thread
    import threading
    q_sizes = []
    stop_polling = False
    
    def poll_queue():
        while not stop_polling:
            q_sizes.append(engine.audio_queue.qsize())
            time.sleep(0.01)
            
    poller = threading.Thread(target=poll_queue)
    poller.start()
    
    start_time = time.time()
    
    # The chunker is called inside engine.speak. We will trace the synthesis inside the worker.
    # To do this safely, we just use the real engine but we already patched the player.
    engine.speak(text, blocking=True)
    
    stop_polling = True
    poller.join()
    
    end_time = time.time()
    
    print("\n--- Results ---")
    print(f"Total trace time: {end_time - start_time:.3f}s")
    print(f"Total plays: {len(trace_player.play_starts)}")
    
    for i in range(len(trace_player.play_starts)):
        start_p = trace_player.play_starts[i] - start_time
        end_p = trace_player.play_ends[i] - start_time
        duration = end_p - start_p
        gap = 0
        if i > 0:
            gap = trace_player.play_starts[i] - trace_player.play_ends[i-1]
        print(f"Play {i}: start at {start_p:.3f}s, end at {end_p:.3f}s (duration {duration:.3f}s) - Gap from previous: {gap:.3f}s")
        
    print(f"\nQueue Occupancy (max): {max(q_sizes)}")
    # We need to know if the queue ever became empty between chunks
    # We can check the q_sizes list after the first non-zero.
    first_non_zero = next((i for i, x in enumerate(q_sizes) if x > 0), -1)
    if first_non_zero != -1:
        empty_counts = q_sizes[first_non_zero:].count(0)
        print(f"Queue became empty {empty_counts} times after initial fill.")

if __name__ == '__main__':
    main()
