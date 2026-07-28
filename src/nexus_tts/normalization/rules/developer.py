import re
from typing import Optional
from nexus_tts.types import TTSToken
from ..core import BaseNormalizationRule, TokenContext

class DeveloperFormatRule(BaseNormalizationRule):
    name = "DeveloperFormatRule"
    priority = 80
    supported_locales = ["any"]

    def __init__(self):
        self.hex_re = re.compile(r'^0x[0-9a-fA-F]+$')
        self.bin_re = re.compile(r'^0b[01]+$')
        self.version_re = re.compile(r'^v?\d+\.\d+(?:\.\d+)?(?:-\w+)?$', re.IGNORECASE)

    def can_handle(self, token: TTSToken, context: Optional[TokenContext]) -> bool:
        return bool(self.hex_re.match(token.text) or 
                    self.bin_re.match(token.text) or 
                    self.version_re.match(token.text))

    def normalize(self, token: TTSToken, context: Optional[TokenContext], locale: str) -> str:
        # Hexadecimal
        if self.hex_re.match(token.text):
            spoken = " ".join(list(token.text[2:]))
            return f"hex {spoken}"
            
        # Binary
        if self.bin_re.match(token.text):
            spoken = " ".join(list(token.text[2:]))
            return f"binary {spoken}"
            
        # Version
        if self.version_re.match(token.text):
            clean = token.text.lower()
            if clean.startswith('v'):
                clean = clean[1:]
            
            from .numbers import NumberRule
            nr = NumberRule()
            
            parts = []
            for p in clean.split('.'):
                if '-' in p:
                    num_part, str_part = p.split('-', 1)
                    parts.append(f"{nr._convert_integer(int(num_part), locale)} dash {str_part}")
                else:
                    parts.append(nr._convert_integer(int(p), locale))
                    
            spoken = " point ".join(parts)
            
            # Check context to see if "version" is needed
            if context and context.type_name == "IMPLICIT_VERSION":
                return spoken # Already preceded by 'Python' or 'Version'
            return f"version {spoken}"
            
        return token.text
