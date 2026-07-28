import re
import logging
import random
import unicodedata
from typing import Dict, Any, List
from .types import TTSToken, SpeechIntent, SpeechStructure, SpeechDetectionResult
from .rules.priority_registry import PriorityRegistry, Candidate

logger = logging.getLogger("NexusTTS.Pipeline")

class BasePipelineLayer:
    def process(self, tokens: List[TTSToken], context: Dict[str, Any]) -> List[TTSToken]:
        raise NotImplementedError
    def _apply_to_text_tokens(self, tokens: List[TTSToken], func) -> List[TTSToken]:
        for token in tokens:
            if token.type == "TEXT" and not token.locked: token.text = func(token.text)
        return tokens
    def _split_text_by_regex(self, tokens: List[TTSToken], pattern: re.Pattern, new_type: str, lock: bool = True) -> List[TTSToken]:
        new_tokens = []
        for token in tokens:
            if token.type != "TEXT" or token.locked: new_tokens.append(token); continue
            last_end = 0
            for match in pattern.finditer(token.text):
                if match.start() > last_end: new_tokens.append(TTSToken(text=token.text[last_end:match.start()], original=token.original, type="TEXT"))
                new_tokens.append(TTSToken(text=match.group(0), original=token.original, type=new_type, locked=lock))
                last_end = match.end()
            if last_end < len(token.text): new_tokens.append(TTSToken(text=token.text[last_end:], original=token.original, type="TEXT"))
        return new_tokens

class RobustnessLayer(BasePipelineLayer):
    """Phase 6: Handles Unicode, Stripping, and Fallback Dictionary."""
    def __init__(self):
        # Strip rare non-latin chars, but keep Currency Symbols (\u20A0-\u20CF)
        self.clean_re = re.compile(r'[^\x00-\x7F\u0080-\u00FF\u0100-\u017F\u0180-\u024F\u1E00-\u1EFF\u20A0-\u20CF]')
        
    def process(self, tokens: List[TTSToken], context: Dict[str, Any]) -> List[TTSToken]:
        def clean(t):
            # 1. Unicode Normalization
            t = unicodedata.normalize('NFC', t)
            # 2. Strip emojis and problematic control codes/unrecognized symbols
            t = self.clean_re.sub('', t)
            return t
        return self._apply_to_text_tokens(tokens, clean)

from .normalization import (
    TextNormalizationEngine, RuleRegistry, PatternContextInference,
    NumberRule, CurrencyRule, MeasurementRule, DateTimeRule, 
    InternetRule, DeveloperFormatRule, FractionRule, RepetitionProtectionRule
)

class AdvancedNormalizationLayer(BasePipelineLayer):
    """
    Phase 2: Context-aware modular text normalization.
    """
    def __init__(self, debug: bool = False):
        self.registry = RuleRegistry()
        self.registry.register(NumberRule())
        self.registry.register(CurrencyRule())
        self.registry.register(MeasurementRule())
        self.registry.register(DateTimeRule())
        self.registry.register(InternetRule())
        self.registry.register(DeveloperFormatRule())
        self.registry.register(FractionRule())
        self.registry.register(RepetitionProtectionRule())
        
        self.engine = TextNormalizationEngine(
            registry=self.registry,
            context_inferences=[PatternContextInference()],
            locale="en-US", # Can be configured dynamically later
            debug_mode=debug
        )
        
    def process(self, tokens: List[TTSToken], context: Dict[str, Any]) -> List[TTSToken]:
        # Merge existing text tokens back to raw string for robust re-tokenization
        raw_text = " ".join(t.text for t in tokens if not t.locked)
        if not raw_text:
            return tokens
            
        new_tokens = self.engine.tokenize(raw_text)
        new_tokens = self.engine.process(new_tokens)
        
        # We replace all non-locked text tokens with the engine's output
        final_tokens = []
        for t in tokens:
            if t.locked:
                final_tokens.append(t)
            else:
                final_tokens.extend(new_tokens)
                new_tokens = [] # Prevent duplication if there were multiple unlocked tokens
                
        return final_tokens

class SpeechIntentDetectionLayer(BasePipelineLayer):
    """Phase 3: Analyzes clean text to detect structural and sentence intents."""
    def __init__(self):
        # Structural Patterns
        self.heading_re = re.compile(r'^#+\s+.*|^[A-Z0-9\s_]{5,}$')
        self.bullet_re = re.compile(r'^\s*[-•*]\s+')
        self.numbered_re = re.compile(r'^\s*\d+\.\s+')
        self.quote_re = re.compile(r'".*?"|\'.*?\'')
        self.paren_re = re.compile(r'\(.*?\)')
        
        # Sentence Boundary (avoiding abbreviations)
        self.abbrev_lookbehind = r'(?<!\bMr)(?<!\bMrs)(?<!\bMs)(?<!\bDr)(?<!\bProf)(?<!\bSr)(?<!\bJr)(?<!\betc)'
        self.boundary_re = re.compile(self.abbrev_lookbehind + r'[.!?…]+$', flags=re.IGNORECASE)
        
        # Command Verbs
        self.command_verbs = {"run", "execute", "stop", "read", "start", "print", "delete", "create", "update", "restart", "initialize", "load", "save", "open", "close", "play", "pause", "resume", "skip", "do", "please"}

    def process(self, tokens: List[TTSToken], context: Dict[str, Any]) -> List[TTSToken]:
        debug = context.get('debug', False)
        
        for token in tokens:
            if token.type != "TEXT" or token.locked:
                continue
                
            text = token.text.strip()
            if not text:
                continue
                
            result = SpeechDetectionResult()
            
            # Sentence Boundary Detection
            if self.boundary_re.search(text):
                result.sentence_boundary = True
                
            # Structural Detection
            if self.heading_re.match(text):
                result.structures.append(SpeechStructure.HEADING)
            if self.bullet_re.match(text):
                result.structures.append(SpeechStructure.BULLET_LIST)
            if self.numbered_re.match(text):
                result.structures.append(SpeechStructure.NUMBERED_LIST)
            if self.quote_re.search(text):
                result.structures.append(SpeechStructure.QUOTE)
            if self.paren_re.search(text):
                result.structures.append(SpeechStructure.PARENTHETICAL)
                
            # Intent Classification
            clean_end = re.sub(r'["\')\]}]+$', '', text).strip()
            if clean_end.endswith('?'):
                result.intent = SpeechIntent.QUESTION
                result.trigger_rule = "QuestionMark"
                result.reason = "Ends with '?'"
            elif clean_end.endswith('!'):
                result.intent = SpeechIntent.EXCLAMATION
                result.trigger_rule = "ExclamationMark"
                result.reason = "Ends with '!'"
            else:
                first_word = text.split()[0].lower() if text else ""
                first_word_clean = re.sub(r'^[^a-z0-9]+', '', first_word)
                if first_word_clean in self.command_verbs:
                    result.intent = SpeechIntent.COMMAND
                    result.trigger_rule = "ImperativeVerb"
                    result.reason = f"Starts with imperative verb '{first_word_clean}'"
                else:
                    result.intent = SpeechIntent.STATEMENT
                    result.trigger_rule = "DefaultStatement"
                    result.reason = "Fallback to default statement"
                    
            token.metadata['speech_metadata'] = result
            
            if debug:
                structures_str = [s.name for s in result.structures]
                logger.info(
                    f"[SpeechIntentDetectionLayer] Intent: {result.intent.name}, "
                    f"Structures: {structures_str}, "
                    f"Boundary: {result.sentence_boundary} | "
                    f"Rule: {result.trigger_rule} | Reason: {result.reason}"
                )
                
        return tokens


class ContextDetectionLayer(BasePipelineLayer):
    def __init__(self):
        self.colon_re = re.compile(r'\b(\d{1,2}):(\d{1,})\b')
        self.dot_re = re.compile(r'(\d)\.(\d)')
        self.version_re = re.compile(r'\bv\d+\.\d+(\.\d+)?\b|\b\d+\.\d+\.\d+\b', re.IGNORECASE)
        self.sci_re = re.compile(r'\d+(\.\d+)?[eE][+-]?\d+')
        self.pwr_re = re.compile(r'\d+\^\d+')
        self.emp_re = re.compile(r'\*(.*?)\*')
        self.registry = PriorityRegistry()
        
    def process(self, tokens: List[TTSToken], context: Dict[str, Any]) -> List[TTSToken]:
        debug = context.get('debug', False)
        def pe(text): return self.emp_re.sub(r'__EMP_START__\1__EMP_END__', text)
        tokens = self._apply_to_text_tokens(tokens, pe)
        
        new_tokens = []
        for token in tokens:
            if token.type != "TEXT" or token.locked:
                new_tokens.append(token)
                continue
                
            candidates: List[Candidate] = []
            
            def add_candidates(pattern, token_type):
                rule_meta = self.registry.get_rule(token_type)
                if not rule_meta: return
                for match in pattern.finditer(token.text):
                    candidates.append(Candidate(
                        start_index=match.start(),
                        end_index=match.end(),
                        matched_text=match.group(0),
                        token_type=token_type,
                        rule_metadata=rule_meta
                    ))
            
            add_candidates(self.sci_re, "SCIENTIFIC")
            add_candidates(self.pwr_re, "MATH_POWER")
            add_candidates(self.version_re, "VERSION")
            add_candidates(self.dot_re, "DECIMAL")
            
            # Custom logic for Time/Ratio
            for m in self.colon_re.finditer(token.text):
                h, ms = int(m.group(1)), m.group(2)
                is_time = len(ms) >= 2 and int(ms) < 60 and h <= 24
                tok_type = "TIME" if is_time else "RATIO"
                rule_meta = self.registry.get_rule(tok_type)
                if rule_meta:
                    candidates.append(Candidate(
                        start_index=m.start(),
                        end_index=m.end(),
                        matched_text=m.group(0),
                        token_type=tok_type,
                        rule_metadata=rule_meta
                    ))
            
            if not candidates:
                new_tokens.append(token)
                continue
                
            winners = self.registry.resolve_conflicts(candidates, debug=debug)
            
            last_end = 0
            for winner in winners:
                if winner.start_index > last_end:
                    new_tokens.append(TTSToken(text=token.text[last_end:winner.start_index], original=token.original, type="TEXT"))
                new_tokens.append(TTSToken(text=winner.matched_text, original=token.original, type=winner.token_type, locked=True))
                last_end = winner.end_index
                
            if last_end < len(token.text):
                new_tokens.append(TTSToken(text=token.text[last_end:], original=token.original, type="TEXT"))
                
        return new_tokens

class EmotionDetectionLayer(BasePipelineLayer):
    def __init__(self):
        try:
            from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
            self.analyzer = SentimentIntensityAnalyzer()
        except ImportError:
            self.analyzer = None
        self.markup_re = re.compile(r'\[(happy|sad|angry|urgent|serious|excited)\]', re.IGNORECASE)
    def process(self, tokens: List[TTSToken], context: Dict[str, Any]) -> List[TTSToken]:
        full_text = " ".join([t.text for t in tokens if not t.locked])
        match = self.markup_re.search(full_text)
        if match:
            emotion = match.group(1).lower()
            context['explicit_emotion'] = emotion
            if emotion in ['happy', 'excited']: context['sentiment_score'] = 0.8
            elif emotion in ['sad', 'serious']: context['sentiment_score'] = -0.8
            elif emotion == 'angry': context['sentiment_score'] = -0.9
            elif emotion == 'urgent': context['sentiment_score'] = 0.5; context['is_urgent'] = True
            def rm(t): return self.markup_re.sub('', t).strip()
            tokens = self._apply_to_text_tokens(tokens, rm)
        elif self.analyzer:
            scores = self.analyzer.polarity_scores(full_text); context['sentiment_score'] = scores['compound']
        return tokens

class BaseSemanticExpansionLayer(BasePipelineLayer):
    # This was fully replaced by TextNormalizationEngine rules
    def process(self, tokens: List[TTSToken], context: Dict[str, Any]) -> List[TTSToken]:
        return tokens

class ProsodyEmotionLayer(BasePipelineLayer):
    def __init__(self):
        self.list_active = False; self.list_counter = 0
        self.ordinals = ["", "First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh", "Eighth", "Ninth", "Tenth", "Eleventh", "Twelfth", "Thirteenth", "Fourteenth", "Fifteenth", "Sixteenth", "Seventeenth", "Eighteenth", "Nineteenth", "Twentieth"]
        conjunctions = ["but", "because", "however", "therefore", "which", "whereas", "although"]
        self.conjunctions = [(re.compile(r'\s+\b' + w + r'\b', flags=re.IGNORECASE), f', {w}') for w in conjunctions]
        self.bullet_re = re.compile(r'^[-•]\s+'); self.num1_re = re.compile(r'^1\.\s+'); self.num2_re = re.compile(r'^(\d+)\.\s+')
        self.emdash_re = re.compile(r'—'); self.parens_re = re.compile(r'\s*\((.*?)\)\s*'); self.ws_re = re.compile(r'[ \t]+'); self.ell_re = re.compile(r'\.{3,}')
    def process(self, tokens: List[TTSToken], context: Dict[str, Any]) -> List[TTSToken]:
        sentiment = context.get('sentiment_score', 0.0); is_urgent = context.get('is_urgent', False)
        def ap(t):
            if not t: return ""
            t = t.replace("__EMP_START__", ", ").replace("__EMP_END__", ", ")
            if sentiment > 0.4:
                if t.endswith('.'): t = t[:-1] + '!'
                elif not t.endswith(('!', '?', '...')): t = t.strip() + '!'
            elif sentiment < -0.4:
                if t.endswith('.'): t = t[:-1] + '…'
                elif not t.endswith(('!', '?', '…', '...')): t = t.strip() + '…'
            if is_urgent:
                t = t.replace(",", "").replace(".", "!"); t = t.upper() if len(t) < 30 else t
            if t.rstrip().endswith('?'): context['intent'] = 'question'
            elif t.rstrip().endswith('!'): context['intent'] = 'exclamatory'
            for p, r in self.conjunctions:
                if sentiment > 0.4 or is_urgent: t = p.sub(f' {r[2:]}', t)
                elif sentiment < -0.4: t = p.sub(f', , {r[2:]}', t)
                else: t = p.sub(r, t)
            t = t.replace('\\n', '\n'); t = self.ell_re.sub('... ', t)
            lines = t.split('\n'); processed = []
            for line in lines:
                clean = line.strip()
                if clean.isupper() and len(clean) > 5:
                    processed.append(line + "...")
                    self.list_active = False
                elif self.bullet_re.match(clean) or self.num1_re.match(clean) or self.num2_re.match(clean):
                    self.list_counter += 1
                    word = self.ordinals[self.list_counter] if self.list_counter < len(self.ordinals) else str(self.list_counter)
                    nl = self.bullet_re.sub(f'{word}, ', line) if self.bullet_re.match(clean) else re.sub(r'^\d+\.\s+', f'{word}, ', line)
                    processed.append(nl + ","); self.list_active = True
                else:
                    if clean and self.list_active:
                        if processed: processed[-1] = processed[-1].rstrip(',') + "."
                        self.list_counter = 0; self.list_active = False
                    processed.append(line)
                    if clean: self.list_counter = 0; self.list_active = False
            t = '\n'.join(processed); t = self.emdash_re.sub('... ', t); t = self.parens_re.sub(r', \1, ', t); t = t.replace(",", ", ").replace(";", "; ").replace("?", "? "); t = re.sub(r'([.!?])([!?.])', r'\1', t)
            return self.ws_re.sub(' ', t).strip()

        import uuid
        
        # Build sentence-level string with collision-safe placeholders for locked tokens
        placeholders = {}
        text_parts = []
        for i, t in enumerate(tokens):
            if t.locked or t.type != "TEXT":
                marker = f"__TOKEN_{uuid.uuid4().hex}__"
                placeholders[marker] = t
                text_parts.append(marker)
            else:
                text_parts.append(t.text)
                
        full_text = "".join(text_parts)
        
        # Apply prosody rules to the sentence as a whole
        processed_text = ap(full_text)
        
        # Reconstruct tokens
        new_tokens = []
        pattern = re.compile(r'(__TOKEN_[a-f0-9]{32}__)')
        parts = pattern.split(processed_text)
        
        for part in parts:
            if not part:
                continue
            if part in placeholders:
                new_tokens.append(placeholders[part])
            else:
                clean_part = part
                if clean_part.strip() or clean_part.isspace(): # Keep spaces if they were added
                    new_tokens.append(TTSToken(text=clean_part, original=clean_part, type="TEXT"))
                    
        return new_tokens

class PronunciationResolutionLayer(BasePipelineLayer):
    def __init__(self, engine):
        self.engine = engine

    def process(self, tokens: List[TTSToken], context: Dict[str, Any]) -> List[TTSToken]:
        debug = context.get('debug', False)
        for token in tokens:
            self.engine.process_token(token, debug=debug)
        return tokens

class SpeechRenderingPolicyLayer(BasePipelineLayer):
    def __init__(self, engine):
        self.engine = engine

    def process(self, tokens: List[TTSToken], context: Dict[str, Any]) -> List[TTSToken]:
        debug = context.get('debug', False)
        for token in tokens:
            self.engine.process_token(token, context, debug=debug)
        return tokens

class TokenToSpeechMappingLayer(BasePipelineLayer):
    def process(self, tokens: List[TTSToken], context: Dict[str, Any]) -> List[TTSToken]: return tokens

class TTSPipeline:
    def __init__(self, debug: bool = False):
        self.debug = debug
        
        # Initialize Pronunciation Engine
        import os
        from .pronunciation.loader import ResourceLoader
        from .pronunciation.engine import PronunciationResolutionEngine
        from .pronunciation.resolvers import DictionaryResolver, RegexResolver, FallbackResolver
        
        # Base path relative to this file
        base_dir = os.path.dirname(os.path.abspath(__file__))
        resources_dir = os.path.join(base_dir, 'resources', 'dictionaries')
        
        loader = ResourceLoader(resources_dir)
        user_dict = loader.load_dictionary('user.yaml')
        tech_dict = loader.load_dictionary('tech.yaml')
        regex_rules = loader.load_regex_rules('regex_rules.yaml')
        
        resolvers = [
            DictionaryResolver("UserDictResolver", 1, user_dict),
            DictionaryResolver("TechDictResolver", 10, tech_dict),
            RegexResolver("BuiltInRegexResolver", 20, regex_rules),
            FallbackResolver()
        ]
        
        pronunciation_engine = PronunciationResolutionEngine(resolvers)
        
        # Initialize Rendering Policy Engine
        from .rendering.registry import RenderingRuleRegistry
        from .rendering.engine import RenderingPolicyEngine
        from .rendering.rules import IntentRenderingRule, EmotionRenderingRule, ContextRenderingRule
        
        rendering_registry = RenderingRuleRegistry()
        rendering_registry.register(IntentRenderingRule())
        rendering_registry.register(EmotionRenderingRule())
        rendering_registry.register(ContextRenderingRule())
        rendering_engine = RenderingPolicyEngine(rendering_registry)
        
        self.layers = [
            RobustnessLayer(),
            AdvancedNormalizationLayer(self.debug),
            SpeechIntentDetectionLayer(),
            ContextDetectionLayer(), 
            EmotionDetectionLayer(), 
            BaseSemanticExpansionLayer(), 
            ProsodyEmotionLayer(), 
            PronunciationResolutionLayer(pronunciation_engine),
            SpeechRenderingPolicyLayer(rendering_engine),
            TokenToSpeechMappingLayer()
        ]
    def process_tokens(self, text: str) -> List[TTSToken]:
        tokens = [TTSToken(text=text, original=text)]
        context = {'debug': self.debug}
        if self.debug: logger.info(f"[Pipeline In] {text}")
        for layer in self.layers:
            try:
                tokens = layer.process(tokens, context)
                if self.debug: logger.info(f"[{layer.__class__.__name__}] {' '.join([t.text for t in tokens])}")
            except Exception as e:
                logger.error(f"Layer {layer.__class__.__name__} failed: {e}")
        return tokens

    def process(self, text: str) -> str:
        tokens = self.process_tokens(text)
        res = " ".join([t.metadata['pronunciation'].resolved_pronunciation if 'pronunciation' in t.metadata else t.text for t in tokens])
        res = re.sub(r'\[(happy|sad|angry|urgent|serious|excited)\]', '', res, flags=re.IGNORECASE)
        res = re.sub(r'([.!?])\s*([.!?])', r'\1', res); res = re.sub(r'\s+([,.!?;:])', r'\1', res)
        return re.sub(r'\s+', ' ', res).strip().rstrip(',')
