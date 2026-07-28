import re
from typing import Optional, List
from nexus_tts.types import TTSToken
from ..core import BaseNormalizationRule, TokenContext

class RepetitionProtectionRule(BaseNormalizationRule):
    name = "RepetitionProtectionRule"
    priority = 20 # Runs after expansions
    supported_locales = ["any"]

    def can_handle(self, token: TTSToken, context: Optional[TokenContext]) -> bool:
        # This rule operates globally on the stream, but we hook it into individual tokens
        # if they appear to be part of a repeating chain.
        # Actually, since the engine calls rules per-token, we can just detect if the token
        # text is a repeating character (e.g., AAAAAA)
        return bool(re.match(r'^(.)\1{4,}$', token.text, re.IGNORECASE))

    def normalize(self, token: TTSToken, context: Optional[TokenContext], locale: str) -> str:
        # Prevent hallucination on "AAAAAAAAAA" by spacing it out so it's read as individual characters,
        # or inserting natural pauses, rather than letting a 50-char monolithic string crash the model.
        
        # E.g., AAAAAAAA -> A A A A A A A A
        # Since we must preserve user intent and NOT truncate, we expand it safely.
        char = token.text[0]
        # Max out how many we join before inserting a comma to force the backend to breathe
        safe_chunks = []
        for i in range(0, len(token.text), 5):
            safe_chunks.append(" ".join(list(token.text[i:i+5])))
            
        return ", ".join(safe_chunks)
