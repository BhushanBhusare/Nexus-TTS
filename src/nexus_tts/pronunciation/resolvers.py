import re
from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any
from ..types import TTSToken, PronunciationMetadata

class PronunciationResolver(ABC):
    """
    Abstract base class for pronunciation resolvers.
    """
    def __init__(self, name: str, priority: int):
        self.name = name
        self.priority = priority

    @abstractmethod
    def resolve(self, text: str) -> Optional[PronunciationMetadata]:
        """
        Attempts to resolve pronunciations within the given text.
        Returns PronunciationMetadata if successful (at least one change), else None.
        """
        pass

class DictionaryResolver(PronunciationResolver):
    """
    Resolves pronunciation using dictionary lookup for whole words.
    Uses regex boundary matching for efficiency.
    """
    def __init__(self, name: str, priority: int, dictionary: Dict[str, Any]):
        super().__init__(name, priority)
        self.dictionary_exact = {}
        
        for key, value in dictionary.items():
            if isinstance(value, dict) and value.get("enabled", True):
                self.dictionary_exact[key] = value.get("pronunciation", key)
            elif isinstance(value, str):
                self.dictionary_exact[key] = value

        if self.dictionary_exact:
            # Sort keys by length descending to match longest phrases first
            sorted_keys = sorted(self.dictionary_exact.keys(), key=len, reverse=True)
            keys_pattern = '|'.join(re.escape(k) for k in sorted_keys)
            self.pattern = re.compile(r'\b(' + keys_pattern + r')\b')
        else:
            self.pattern = None

    def resolve(self, text: str) -> Optional[PronunciationMetadata]:
        if not self.pattern:
            return None

        def repl(match):
            return self.dictionary_exact.get(match.group(1), match.group(1))

        resolved = self.pattern.sub(repl, text)
        if resolved != text:
            return PronunciationMetadata(
                resolved_pronunciation=resolved,
                source=f"{self.name} (dict)",
                resolver=self.name,
                confidence=1.0
            )
        return None

class RegexResolver(PronunciationResolver):
    """
    Resolves pronunciation using regular expression patterns.
    """
    def __init__(self, name: str, priority: int, patterns: List[Dict[str, str]]):
        super().__init__(name, priority)
        self.compiled_patterns = []
        for item in patterns:
            try:
                pattern = re.compile(item['pattern'])
                self.compiled_patterns.append((pattern, item['replacement']))
            except re.error:
                continue

    def resolve(self, text: str) -> Optional[PronunciationMetadata]:
        if not self.compiled_patterns:
            return None

        resolved = text
        for pattern, replacement in self.compiled_patterns:
            resolved = pattern.sub(replacement, resolved)
            
        if resolved != text:
            return PronunciationMetadata(
                resolved_pronunciation=resolved,
                source=f"{self.name} (regex)",
                resolver=self.name,
                confidence=0.8
            )
        return None

class FallbackResolver(PronunciationResolver):
    """
    Lowest priority resolver that just returns the text as its pronunciation.
    """
    def __init__(self):
        super().__init__("FallbackResolver", priority=1000)

    def resolve(self, text: str) -> Optional[PronunciationMetadata]:
        return PronunciationMetadata(
            resolved_pronunciation=text,
            source="Fallback",
            resolver=self.name,
            confidence=0.1
        )
