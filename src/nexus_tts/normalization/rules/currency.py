import re
from typing import Optional
from nexus_tts.types import TTSToken
from ..core import BaseNormalizationRule, TokenContext
from .numbers import NumberRule

class CurrencyRule(BaseNormalizationRule):
    name = "CurrencyRule"
    priority = 90
    supported_locales = ["any"]
    
    def __init__(self):
        self.num_rule = NumberRule()
        # Symbol to (Major Unit, Minor Unit)
        self.currencies = {
            "$": ("dollars", "cents"),
            "usd": ("dollars", "cents"),
            "€": ("euros", "cents"),
            "eur": ("euros", "cents"),
            "£": ("pounds", "pence"),
            "gbp": ("pounds", "pence"),
            "¥": ("yen", None),
            "jpy": ("yen", None),
            "₹": ("rupees", "paise"),
            "inr": ("rupees", "paise"),
            "rs": ("rupees", "paise")
        }

    def can_handle(self, token: TTSToken, context: Optional[TokenContext]) -> bool:
        return (context is not None and 
                context.type_name in ("CURRENCY_VALUE", "CURRENCY_SYMBOL"))

    def normalize(self, token: TTSToken, context: Optional[TokenContext], locale: str) -> str:
        if context.type_name == "CURRENCY_SYMBOL":
            # The symbol itself is silenced, the value token will handle spelling it out
            return ""
            
        sym = context.properties.get("symbol", "").lower()
        if sym not in self.currencies:
            return token.text
            
        major, minor = self.currencies[sym]
        
        # Override locale for INR explicitly
        effective_locale = "en-IN" if sym in ("₹", "inr", "rs") else "en-US"
        
        clean_val = token.text.replace(",", "")
        if context.properties.get("attached") == "prefix":
            clean_val = clean_val[len(sym):]
        elif context.properties.get("attached") == "suffix":
            clean_val = clean_val[:-len(sym)]
            
        if "." in clean_val:
            parts = clean_val.split(".")
            whole = self.num_rule._convert_integer(int(parts[0]) if parts[0] else 0, effective_locale)
            
            # Format fraction as integer (e.g. .75 -> seventy-five)
            frac_val = int(parts[1].ljust(2, '0')[:2]) # pad to 2 decimals
            
            if minor and frac_val > 0:
                frac = self.num_rule._convert_integer(frac_val, effective_locale)
                return f"{whole} {major} and {frac} {minor}"
            else:
                return f"{whole} {major}"
        else:
            try:
                whole = self.num_rule._convert_integer(int(clean_val), effective_locale)
                return f"{whole} {major}"
            except:
                return token.text
