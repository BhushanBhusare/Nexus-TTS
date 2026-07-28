import re
import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from nexus_tts.types import TTSToken, NormalizationTrace

logger = logging.getLogger("NexusTTS.Normalization")

@dataclass
class TokenContext:
    type_name: str
    confidence: float
    properties: Dict[str, Any]

class BaseContextInference:
    """
    Analyzes a sequence of tokens to assign contextual meaning
    to specific tokens based on their neighbors.
    """
    def infer_context(self, tokens: List[TTSToken], index: int, window_size: int = 3) -> Optional[TokenContext]:
        raise NotImplementedError

class BaseNormalizationRule:
    """
    Base class for all normalization rules.
    """
    name: str = "BaseRule"
    priority: int = 100
    supported_locales: List[str] = ["en-US"]

    def can_handle(self, token: TTSToken, context: Optional[TokenContext]) -> bool:
        raise NotImplementedError

    def normalize(self, token: TTSToken, context: Optional[TokenContext], locale: str) -> str:
        raise NotImplementedError

class RuleRegistry:
    """
    Manages pluggable normalization rules.
    """
    def __init__(self):
        self._rules: List[BaseNormalizationRule] = []

    def register(self, rule: BaseNormalizationRule):
        self._rules.append(rule)
        self._rules.sort(key=lambda r: r.priority, reverse=True) # Highest priority first
        logger.debug(f"Registered Normalization Rule: {rule.name} (Priority {rule.priority})")

    def get_rules(self, locale: str) -> List[BaseNormalizationRule]:
        return [r for r in self._rules if locale in r.supported_locales or "any" in r.supported_locales]

class TextNormalizationEngine:
    """
    The main driver for text normalization.
    Raw Text -> Tokenizer -> Context Inference -> Rules -> Normalized Tokens
    """
    def __init__(self, registry: RuleRegistry, context_inferences: List[BaseContextInference], locale: str = "en-US", debug_mode: bool = False):
        self.registry = registry
        self.context_inferences = context_inferences
        self.locale = locale
        self.debug_mode = debug_mode
        # Split text into tokens, preserving all characters including spaces and punctuation
        self.token_split_re = re.compile(r'(\s+)')

    def tokenize(self, text: str) -> List[TTSToken]:
        parts = self.token_split_re.split(text)
        tokens = []
        for p in parts:
            if p:
                t_type = "WHITESPACE" if p.isspace() else "TEXT"
                tokens.append(TTSToken(text=p, original=p, type=t_type))
        return tokens

    def process(self, tokens: List[TTSToken]) -> List[TTSToken]:
        rules = self.registry.get_rules(self.locale)

        for i, token in enumerate(tokens):
            if token.locked or token.type == "WHITESPACE":
                continue
                
            # Separate punctuation
            m = re.match(r'^([.,!?;:()\[\]"\']*)(.*?)([.,!?;:()\[\]"\']*)$', token.text)
            if not m: continue
            prefix, core_text, suffix = m.groups()
            
            if not core_text:
                continue

            # 1. Infer Context
            token_context = None
            for ci in self.context_inferences:
                # pass a temporary token with clean text for context inference
                temp_tokens = list(tokens)
                temp_tokens[i] = TTSToken(text=core_text, original=token.original, type="TEXT")
                ctx = ci.infer_context(temp_tokens, i)
                if ctx:
                    token_context = ctx
                    break # Take the first confident context
                    
            temp_token = TTSToken(text=core_text, original=token.original, type="TEXT")

            # 2. Apply Rules
            for rule in rules:
                if rule.can_handle(temp_token, token_context):
                    original_core = temp_token.text
                    normalized_core = rule.normalize(temp_token, token_context, self.locale)
                    
                    if normalized_core != original_core:
                        token.text = f"{prefix}{normalized_core}{suffix}"
                        if self.debug_mode:
                            ctx_name = token_context.type_name if token_context else "NONE"
                            token.trace.append(NormalizationTrace(
                                rule_name=rule.name,
                                original_text=original_core,
                                normalized_text=normalized_core,
                                context_detected=ctx_name
                            ))
                            logger.info(f"[Normalizer] {rule.name} applied to '{original_core}': -> '{normalized_core}' (Context: {ctx_name})")
                    
                    # Stop after the first high-priority rule handles it successfully
                    break
                    
        return tokens
