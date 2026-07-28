import logging
from typing import Optional
from .config import TTSConfig
from .backends.base import BaseTTSBackend
from .backends.pocket_backend import PocketBackend

class BackendRouter:
    """
    Intelligent Router with Sticky Failover.
    Attempts synthesis. If fails, permanently switches to fallback (if configured).
    """
    
    def __init__(self, config: TTSConfig):
        self.config = config
        self.logger = logging.getLogger("TTS.Router")
        self._current_backend: Optional[BaseTTSBackend] = None
        self._backends = {}

    def get_backend(self, force_reset: bool = False) -> BaseTTSBackend:
        """
        Get the currently active backend.
        If none active or reset requested, starts from top of priority list.
        """
        if self._current_backend and not force_reset:
            return self._current_backend

        # Default: Start with first priority
        return self._load_backend(self.config.backend_priority[0])

    def report_failure(self, failed_backend: BaseTTSBackend):
        """
        Called when a backend fails during synthesis.
        Switches sticky pointer to next available backend.
        """
        self.logger.warning(f"Backend '{failed_backend.name}' failed. Routing failover...")
        
        try:
            # 1. Try exact match
            current_idx = self.config.backend_priority.index(failed_backend.name)
        except ValueError:
            # 2. Try partial match if name differs (e.g. edge vs edge-tts) or default to 0
            self.logger.warning(f"Backend name mismatch '{failed_backend.name}' not in priority list. Resetting to start.")
            current_idx = 0

        try:
            next_idx = current_idx + 1
            
            if next_idx < len(self.config.backend_priority):
                next_name = self.config.backend_priority[next_idx]
                self.logger.warning(f"Switching to fallback information: {next_name}")
                new_backend = self._load_backend(next_name)
                
                if self.config.sticky_failover:
                    self._current_backend = new_backend
                    
                return new_backend
            else:
                self.logger.error("No more backends available.")
                raise RuntimeError("All TTS backends exhausted.")
                
        except ValueError:
             # Current not in list? reset
             self._current_backend = None
             raise RuntimeError("Backend configuration error.")

    def _load_backend(self, name: str) -> BaseTTSBackend:
        if name in self._backends:
            return self._backends[name]

        if name == "pocket":
            b = PocketBackend(self.config)
        else:
            raise ValueError(f"Unknown backend: {name}")

        b.load()
        b.warmup()
        self._backends[name] = b
        
        if self.config.sticky_failover and self._current_backend is None:
             self._current_backend = b
             
        return b
