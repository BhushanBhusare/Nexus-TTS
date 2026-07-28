import re
from typing import List, Optional
from .core import BaseContextInference, TokenContext, TTSToken

class PatternContextInference(BaseContextInference):
    """
    Infers context using regex patterns and token windows.
    """
    def __init__(self):
        # Window keywords
        self.otp_keywords = {"otp", "pin", "code", "password", "token", "verification", "auth"}
        self.currency_symbols = {"$", "€", "£", "¥", "₹", "rs", "usd", "eur", "gbp", "jpy", "inr"}
        self.flight_keywords = {"flight", "ai", "ba", "ua", "aa"}
        
    def infer_context(self, tokens: List[TTSToken], index: int, window_size: int = 4) -> Optional[TokenContext]:
        token = tokens[index]
        text_lower = token.text.lower()
        
        # Look around (backward and forward)
        start_idx = max(0, index - window_size)
        end_idx = min(len(tokens), index + window_size + 1)
        
        window_texts = []
        for i in range(start_idx, end_idx):
            if i != index and tokens[i].type == "TEXT":
                window_texts.append(tokens[i].original.lower())
                
        # 1. Currency Detection
        # E.g. "$150" or "₹ 150" or "150 USD"
        if text_lower in self.currency_symbols:
            return TokenContext(type_name="CURRENCY_SYMBOL", confidence=1.0, properties={"symbol": text_lower})
            
        if any(sym in window_texts for sym in self.currency_symbols):
            if re.match(r'^[\d.,]+$', token.text):
                # Find which symbol it was
                sym = next((s for s in window_texts if s in self.currency_symbols), None)
                return TokenContext(type_name="CURRENCY_VALUE", confidence=0.9, properties={"symbol": sym})

        # Attached currency (e.g. "$12.99", "₹150")
        for sym in self.currency_symbols:
            if text_lower.startswith(sym) and re.match(r'^[\d.,]+$', text_lower[len(sym):]):
                return TokenContext(type_name="CURRENCY_VALUE", confidence=1.0, properties={"symbol": sym, "attached": "prefix"})
            if text_lower.endswith(sym) and re.match(r'^[\d.,]+$', text_lower[:-len(sym)]):
                return TokenContext(type_name="CURRENCY_VALUE", confidence=1.0, properties={"symbol": sym, "attached": "suffix"})
                
        # 2. OTP / PIN Detection (Usually preceded by "code", "OTP")
        if re.match(r'^\d+$', token.text):
            if any(kw in window_texts for kw in self.otp_keywords):
                return TokenContext(type_name="OTP_PIN", confidence=0.9, properties={})
                
        # 3. Phone Number Detection
        # Generally 10-12 digits, possibly with dashes/spaces in window
        if re.match(r'^\+?\d{7,15}$', token.text.replace('-', '')):
            # If it's a very long string of digits, and not a currency/OTP, likely a phone number
            return TokenContext(type_name="PHONE_NUMBER", confidence=0.8, properties={})
            
        # 4. Flight Number Detection
        if re.match(r'^[a-zA-Z]{2}\d{1,4}$', token.text):
            if any(kw in window_texts for kw in self.flight_keywords):
                return TokenContext(type_name="FLIGHT_NUMBER", confidence=0.9, properties={})
                
        # 5. Measurement Unit Detection
        measurement_units = {"km", "kg", "cm", "mm", "mg", "ml", "sec", "min", "hr", "gb", "mb", "kb", "tb", "mhz", "ghz", "hz", "%"}
        if text_lower in measurement_units:
            # Check if previous token is a number, skipping whitespace
            prev_idx = index - 1
            while prev_idx >= 0 and tokens[prev_idx].type == "WHITESPACE":
                prev_idx -= 1
            if prev_idx >= 0 and tokens[prev_idx].type == "TEXT":
                # Check the original text, in case it was already converted to words by NumberRule
                if re.match(r'^[\d.,]+$', tokens[prev_idx].original):
                    return TokenContext(type_name="MEASUREMENT_UNIT", confidence=0.9, properties={})
                
        return None
