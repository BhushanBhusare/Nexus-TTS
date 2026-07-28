from typing import Dict, List, Optional
import logging
from .base import BaseBackendAdapter
from .types import BackendCapability, BackendState

logger = logging.getLogger("NexusTTS.BackendRegistry")

class BackendRegistry:
    def __init__(self):
        self._adapters: Dict[str, BaseBackendAdapter] = {}
        self._primary_order: List[str] = []

    def register(self, adapter: BaseBackendAdapter, is_primary: bool = False):
        """Registers a backend adapter and optionally adds it to the primary failover list."""
        self._adapters[adapter.name] = adapter
        if is_primary and adapter.name not in self._primary_order:
            self._primary_order.append(adapter.name)
        logger.debug(f"Registered backend adapter: {adapter.name}")

    def initialize_all(self):
        """Initializes all registered backends."""
        for name, adapter in self._adapters.items():
            try:
                adapter.initialize()
                logger.info(f"Initialized backend: {name}")
            except Exception as e:
                adapter.state = BackendState.FAILED
                logger.error(f"Failed to initialize backend {name}: {e}")

    def get_adapter(self, name: str) -> BaseBackendAdapter:
        """Retrieves a specific backend adapter by name."""
        if name not in self._adapters:
            raise ValueError(f"Backend '{name}' not found in registry.")
        return self._adapters[name]

    def select_best_adapter(self, required_capabilities: List[BackendCapability] = None) -> BaseBackendAdapter:
        """
        Selects the highest-priority adapter that meets the capability requirements
        and is in the READY state (initializes it lazily if in INIT state).
        """
        required_capabilities = required_capabilities or []
        
        # Search the primary order first
        for name in self._primary_order:
            adapter = self._adapters.get(name)
            if adapter:
                if adapter.state == BackendState.INIT:
                    self._initialize_adapter(name, adapter)
                if adapter.state == BackendState.READY:
                    if all(adapter.supports(cap) for cap in required_capabilities):
                        return adapter
                        
        # If no primary adapter fits, search all others
        for name, adapter in self._adapters.items():
            if adapter.state == BackendState.INIT:
                self._initialize_adapter(name, adapter)
            if adapter.state == BackendState.READY:
                if all(adapter.supports(cap) for cap in required_capabilities):
                    logger.warning(f"Primary backends exhausted/incapable. Falling back to {name}")
                    return adapter
                    
        raise RuntimeError(f"No READY backend found supporting capabilities: {required_capabilities}")

    def _initialize_adapter(self, name: str, adapter: BaseBackendAdapter):
        try:
            adapter.initialize()
            logger.info(f"Lazily initialized backend: {name}")
        except Exception as e:
            adapter.state = BackendState.FAILED
            logger.error(f"Failed to initialize backend {name}: {e}")

    def report_failure(self, adapter_name: str):
        """Marks an adapter as FAILED so it won't be selected in subsequent routing."""
        if adapter_name in self._adapters:
            self._adapters[adapter_name].state = BackendState.FAILED
            logger.warning(f"Backend '{adapter_name}' marked as FAILED.")
