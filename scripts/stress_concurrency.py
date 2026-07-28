import time
import threading
from nexus_tts.engine import TTSEngine

def thread_worker(engine, thread_id, num_requests):
    for i in range(num_requests):
        try:
            text = f"Thread {thread_id} synthesizing request {i}"
            engine.speak(text, blocking=True)
            print(f"[{thread_id}] Request {i} completed.")
        except Exception as e:
            print(f"[{thread_id}] Request {i} FAILED: {e}")

def run_concurrency_test():
    print("Initializing Engine for Concurrency Test...")
    engine = TTSEngine()
    
    num_threads = 4
    requests_per_thread = 5
    
    threads = []
    
    t0 = time.perf_counter()
    for i in range(num_threads):
        t = threading.Thread(target=thread_worker, args=(engine, i, requests_per_thread))
        threads.append(t)
        t.start()
        
    for t in threads:
        t.join()
        
    t1 = time.perf_counter()
    
    print("\nConcurrency Test Completed.")
    print(f"Total time for {num_threads * requests_per_thread} concurrent requests: {t1 - t0:.2f} s")
    
    engine.shutdown()

if __name__ == "__main__":
    run_concurrency_test()
