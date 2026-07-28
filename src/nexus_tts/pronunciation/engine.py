import logging
from typing import List, Optional, Dict, Any
import functools
from ..types import TTSToken, PronunciationMetadata
from .resolvers import PronunciationResolver

logger = logging.getLogger("TTS.Pronunciation.Engine")

class PronunciationResolutionEngine:
    """
    Coordinates pronunciation resolution across multiple resolvers.
    Resolvers are evaluated in order of their assigned priority (lowest number first).
    Implements a centralized LRU cache.
    """
    def __init__(self, resolvers: List[PronunciationResolver]):
        # Sort resolvers by priority (ascending, lower is higher priority)
        self.resolvers = sorted(resolvers, key=lambda r: r.priority)
        self._cache_hits = 0
        self._cache_misses = 0

    @functools.lru_cache(maxsize=10000)
    def _resolve_text(self, text: str) -> Optional[PronunciationMetadata]:
        """
        Cached internal resolution logic.
        We cache based purely on the string text.
        """
        current_text = text
        applied_resolvers = []
        final_confidence = 1.0

        for resolver in self.resolvers:
            if resolver.name == "FallbackResolver":
                continue
                
            result = resolver.resolve(current_text)
            if result:
                current_text = result.resolved_pronunciation
                applied_resolvers.append(result.resolver)
                final_confidence = min(final_confidence, result.confidence)

        if current_text != text:
            return PronunciationMetadata(
                resolved_pronunciation=current_text,
                source="Multiple" if len(applied_resolvers) > 1 else "Single",
                resolver=", ".join(applied_resolvers),
                confidence=final_confidence,
                cache_status="MISS" 
            )
            
        # If we got here, no changes were made, use FallbackResolver manually
        return PronunciationMetadata(
            resolved_pronunciation=text,
            source="Fallback",
            resolver="FallbackResolver",
            confidence=0.1,
            cache_status="MISS"
        )


    def process_token(self, token: TTSToken, debug: bool = False) -> None:
        """
        Evaluates the token against the resolvers and updates its metadata.
        """
        text = token.text.strip()
        if not text:
            return

        # Check if already resolved by another layer manually
        if 'pronunciation' in token.metadata:
            return

        # Track cache statistics
        cache_info_before = self._resolve_text.cache_info()

        # Resolve
        result = self._resolve_text(text)
        
        cache_info_after = self._resolve_text.cache_info()
        
        if cache_info_after.hits > cache_info_before.hits:
            self._cache_hits += 1
            cache_status = "HIT"
        else:
            self._cache_misses += 1
            cache_status = "MISS"

        if result:
            # We copy the result to avoid mutating the cached object if downstream modifies it
            final_result = PronunciationMetadata(
                resolved_pronunciation=result.resolved_pronunciation,
                source=result.source,
                resolver=result.resolver,
                confidence=result.confidence,
                cache_status=cache_status
            )
            token.metadata['pronunciation'] = final_result
            
            if debug:
                logger.info(
                    f"[PronunciationResolutionLayer] Resolved '{text}' -> '{final_result.resolved_pronunciation}' | "
                    f"Resolver: {final_result.resolver} | Source: {final_result.source} | Cache: {final_result.cache_status}"
                )
