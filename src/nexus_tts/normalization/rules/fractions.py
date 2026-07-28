import re
from typing import Optional
from nexus_tts.types import TTSToken
from ..core import BaseNormalizationRule, TokenContext

class FractionRule(BaseNormalizationRule):
    name = "FractionRule"
    priority = 75 # Higher than DateTime (60) for common fractions
    supported_locales = ["any"]

    def __init__(self):
        self.fraction_re = re.compile(r'^(\d{1,2})/(\d{1,2})$')

    def can_handle(self, token: TTSToken, context: Optional[TokenContext]) -> bool:
        m = self.fraction_re.match(token.text)
        if m:
            num, den = int(m.group(1)), int(m.group(2))
            # If denominator is a typical fraction base
            if den in (2, 3, 4, 5, 8, 10):
                return True
        return False

    def normalize(self, token: TTSToken, context: Optional[TokenContext], locale: str) -> str:
        # Prevent normalizing dates as fractions (Dates have priority 60)
        match = self.fraction_re.match(token.text)
        if match:
            num_str, den = match.groups()
            
            from .numbers import NumberRule
            nr = NumberRule()
            num = nr._convert_integer(int(num_str), locale)
            
            # Common fractions
            if den == "2":
                return f"{num} half" if num_str == "1" else f"{num} halves"
            if den == "4":
                return f"{num} quarter" if num_str == "1" else f"{num} quarters"
            if den == "3":
                return f"{num} third" if num_str == "1" else f"{num} thirds"
                
            # Generic fallback
            return f"{num} over {den}"
            
        return token.text
