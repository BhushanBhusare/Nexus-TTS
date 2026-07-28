import time
import json
import os
import threading
from typing import Dict, Any, Optional
import logging
from nexus_tts.config import TTSConfig

try:
    import psutil
except ImportError:
    psutil = None

logger = logging.getLogger("TTS.BenchmarkTracker")

class BenchmarkTracker:
    """
    Independent component for collecting synthesis metrics.
    """
    def __init__(self, config: TTSConfig):
        self.config = config
        self.metrics: Dict[str, Any] = {}
        self._start_time = 0.0
        self._synthesis_start = 0.0
        self._first_audio_time = 0.0
        self._processor_start = 0.0
        self._processor_total = 0.0
        self._lock = threading.Lock()

    def start_request(self):
        with self._lock:
            self._start_time = time.time()
            self._first_audio_time = 0.0
            self._processor_total = 0.0
            self.metrics = {
                "cpu_start": psutil.cpu_percent() if psutil else 0.0,
                "memory_start": psutil.Process(os.getpid()).memory_info().rss if psutil else 0
            }

    def start_synthesis(self):
        with self._lock:
            self._synthesis_start = time.time()

    def record_first_audio(self):
        with self._lock:
            if self._first_audio_time == 0.0:
                self._first_audio_time = time.time()
                self.metrics["time_to_first_audio_ms"] = (self._first_audio_time - self._synthesis_start) * 1000.0

    def start_processor(self):
        self._processor_start = time.time()

    def stop_processor(self):
        with self._lock:
            self._processor_total += (time.time() - self._processor_start)

    def finish_request(self, backend_used: str):
        with self._lock:
            end_time = time.time()
            self.metrics["total_rendering_time_ms"] = (end_time - self._start_time) * 1000.0
            self.metrics["processor_overhead_ms"] = self._processor_total * 1000.0
            self.metrics["backend_used"] = backend_used
            
            if psutil:
                self.metrics["cpu_end"] = psutil.cpu_percent()
                self.metrics["memory_end"] = psutil.Process(os.getpid()).memory_info().rss
                
            self._save_report()

    def _save_report(self):
        if not self.config.enable_benchmarks:
            return
            
        report_dir = self.config.benchmark_report_dir
        if not os.path.exists(report_dir):
            os.makedirs(report_dir, exist_ok=True)
            
        report_path = os.path.join(report_dir, f"benchmark_{int(time.time())}.json")
        try:
            with open(report_path, "w") as f:
                json.dump(self.metrics, f, indent=4)
            logger.info(f"Saved benchmark report to {report_path}")
        except Exception as e:
            logger.error(f"Failed to save benchmark report: {e}")
