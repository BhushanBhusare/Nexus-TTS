from dataclasses import dataclass, field
from typing import Tuple, Optional, List

@dataclass
class TTSConfig:
    """
    Configuration for the Streaming Nexus TTS Engine.
    """
    # --- Architecture ---
    enable_cache: bool = True
    cache_dir: Optional[str] = None
    
    # --- Backend Priorities ---
    # 1. Pocket (Online/Offline)
    backend_priority: Tuple[str, ...] = ("pocket",)
    
    # --- Failover behavior ---
    sticky_failover: bool = True  # If we switch to offline, stay there for a bit?
    
    # --- Concurrency ---
    playback_queue_size: int = 10     # Max audio chunks in flight
    synthesis_queue_size: int = 5     # Max text chunks waiting
    
    # --- Debugging ---
    debug_pipeline: bool = False      # Print pipeline layer transitions
    
    # --- Playback ---
    sample_rate: int = 24000
    device_index: int = -1  # Default output device
    
    # --- Pocket TTS Config ---
    pocket_voices: dict = field(default_factory=lambda: {
        "MALE_1": "marius",
        "FEMALE_1": "alba",
        "DEFAULT": "alba"
    })
    pocket_default_voice: str = "alba"
    pocket_cache_dir: Optional[str] = None
    pocket_force_reload_voice: bool = False
    pocket_volume_factor: float = 2.0
    # --- Voice Manager Config ---
    voice_dir: Optional[str] = None
    voice_dirs: Optional[List[str]] = None
    default_voice_profile: str = "DEFAULT"

    # --- Processor Pipeline Config ---
    active_processors: Tuple[str, ...] = ("silence_trimmer", "loudness_normalizer", "audio_validator")
    silence_threshold_db: float = -40.0
    silence_trim_duration_ms: int = 100
    loudness_target_lufs: float = -23.0
    fade_in_ms: int = 10
    fade_out_ms: int = 20

    # --- Benchmarking ---
    enable_benchmarks: bool = False
    benchmark_report_dir: Optional[str] = None
