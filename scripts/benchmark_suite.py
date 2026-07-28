import time
import psutil
import os
import gc

def print_header(title):
    print(f"\n{'='*60}\n{title}\n{'='*60}")

def get_memory_mb():
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / 1024 / 1024

class BenchmarkTracker:
    def __init__(self):
        self.stats = {}
        
    def measure(self, name, func, *args, **kwargs):
        gc.collect()
        mem_before = get_memory_mb()
        t0 = time.perf_counter()
        res = func(*args, **kwargs)
        t1 = time.perf_counter()
        mem_after = get_memory_mb()
        
        duration_ms = (t1 - t0) * 1000
        mem_growth = mem_after - mem_before
        
        self.stats.setdefault(name, []).append((duration_ms, mem_growth))
        return res, duration_ms, mem_growth

def run_benchmarks():
    tracker = BenchmarkTracker()
    print_header("NEXUS TTS - V1.0 BENCHMARK SUITE")
    
    # 1. Cold Start Engine Construction
    print("\nRunning Cold Start Benchmarks...")
    import nexus_tts.engine
    
    # We do the import locally to measure actual engine init
    def init_engine():
        from nexus_tts.engine import TTSEngine
        return TTSEngine()
        
    engine, duration, mem = tracker.measure("Engine_Cold_Init", init_engine)
    print(f"Cold Start Engine Init: {duration:.2f} ms | Memory Growth: {mem:.2f} MB")
    
    # 2. Warm Start Engine Construction
    engine2, duration, mem = tracker.measure("Engine_Warm_Init", init_engine)
    print(f"Warm Start Engine Init: {duration:.2f} ms | Memory Growth: {mem:.2f} MB")
    engine2.shutdown()
    
    # 3. Time To First Audio (Cold)
    # We simulate this by checking how fast speak() processes text and enqueues to the worker
    # We will patch SynthesisWorker to intercept the enqueue
    first_audio_ms = None
    original_enqueue = engine.worker.player_enqueue
    
    def mocked_enqueue(audio_segment):
        nonlocal first_audio_ms
        if first_audio_ms is None:
            first_audio_ms = time.perf_counter()
        original_enqueue(audio_segment)
        
    engine.worker.player_enqueue = mocked_enqueue
    
    text = "This is a cold start synthesis benchmark test."
    t0 = time.perf_counter()
    engine.stream(text) # Use stream to measure true TTFA
    engine.wait()
    t1 = time.perf_counter()
    
    ttfa_ms = (first_audio_ms - t0) * 1000 if first_audio_ms else 0
    total_synth_ms = (t1 - t0) * 1000
    
    print(f"\nCold Synthesis TTFA (Streaming): {ttfa_ms:.2f} ms")
    print(f"Cold Synthesis Total Duration: {total_synth_ms:.2f} ms")
    
    # 4. Time To First Audio (Warm)
    first_audio_ms = None
    t0 = time.perf_counter()
    engine.stream("This is a warm start synthesis test, simulating cached execution.")
    engine.wait()
    t1 = time.perf_counter()
    
    ttfa_warm_ms = (first_audio_ms - t0) * 1000 if first_audio_ms else 0
    total_synth_warm_ms = (t1 - t0) * 1000
    
    print(f"Warm Synthesis TTFA (Streaming): {ttfa_warm_ms:.2f} ms")
    print(f"Warm Synthesis Total Duration: {total_synth_warm_ms:.2f} ms")
    
    # 5. Component Level: Normalization Pipeline
    print("\nRunning Component Benchmarks...")
    from nexus_tts.pipeline import TTSPipeline
    pipeline = TTSPipeline()
    
    test_text = "Wait, let's test a very complex sentence! It costs $1,250.99, weighs 15 kg, and runs at 144 mhz."
    def test_pipeline():
        pipeline.process(test_text)
        
    _, dur_cold, _ = tracker.measure("Pipeline_Cold", test_pipeline)
    print(f"Normalization Pipeline (Cold): {dur_cold:.2f} ms")
    
    for _ in range(5):
        _, dur, _ = tracker.measure("Pipeline_Warm", test_pipeline)
    avg_warm = sum(d[0] for d in tracker.stats["Pipeline_Warm"]) / 5
    print(f"Normalization Pipeline (Warm Avg): {avg_warm:.2f} ms")
    
    # Clean up
    engine.shutdown()

if __name__ == "__main__":
    run_benchmarks()
