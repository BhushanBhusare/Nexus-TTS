import re
from typing import Optional
from nexus_tts.types import TTSToken
from ..core import BaseNormalizationRule, TokenContext

class NumberRule(BaseNormalizationRule):
    name = "NumberRule"
    priority = 50
    supported_locales = ["any"]

    def __init__(self):
        self.num_re = re.compile(r'^-?\d+(?:\.\d+)?$')
        
    def _number_to_words(self, num_str: str, locale: str) -> str:
        # Handles large numbers. For brevity, integrating the standard Western scale.
        # Indian numbering (Lakhs/Crores) will be handled separately if locale is en-IN
        is_negative = num_str.startswith("-")
        clean_num = num_str.lstrip("-")
        
        if "." in clean_num:
            parts = clean_num.split(".")
            whole = self._convert_integer(int(parts[0]), locale)
            frac = " ".join([self._digit_to_word(d) for d in parts[1]])
            res = f"{whole} point {frac}"
        else:
            res = self._convert_integer(int(clean_num), locale)
            
        return f"minus {res}" if is_negative else res

    def _convert_integer(self, num: int, locale: str) -> str:
        if num == 0: return "zero"
        
        if locale == "en-IN":
            return self._convert_indian(num)
        return self._convert_western(num)

    def _convert_western(self, num: int) -> str:
        ones = ["", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
        tens = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
        scales = ["", "thousand", "million", "billion", "trillion"]
        
        words = []
        scale_idx = 0
        while num > 0:
            chunk = num % 1000
            num //= 1000
            if chunk > 0:
                cw = []
                h, rem = chunk // 100, chunk % 100
                if h > 0: cw.append(ones[h] + " hundred")
                if rem > 0:
                    if rem < 20: cw.append(ones[rem])
                    else: cw.append(tens[rem // 10] + ("-" + ones[rem % 10] if rem % 10 > 0 else ""))
                cw.append(scales[scale_idx])
                words = cw + words
            scale_idx += 1
        return " ".join(words).strip()

    def _convert_indian(self, num: int) -> str:
        ones = ["", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
        tens = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
        scales = ["", "thousand", "lakh", "crore"]
        
        if num == 0: return "zero"
        words = []
        
        # Indian scale: 1000 (thousand), 1,00,000 (lakh), 1,00,00,000 (crore)
        # Process last 3 digits first
        chunk = num % 1000
        num //= 1000
        
        if chunk > 0:
            cw = []
            h, rem = chunk // 100, chunk % 100
            if h > 0: cw.append(ones[h] + " hundred")
            if rem > 0:
                if rem < 20: cw.append(ones[rem])
                else: cw.append(tens[rem // 10] + ("-" + ones[rem % 10] if rem % 10 > 0 else ""))
            words = cw + words
            
        scale_idx = 1
        while num > 0:
            chunk = num % 100
            num //= 100
            if chunk > 0:
                cw = []
                if chunk < 20: cw.append(ones[chunk])
                else: cw.append(tens[chunk // 10] + ("-" + ones[chunk % 10] if chunk % 10 > 0 else ""))
                
                # Handling beyond crore (100 crore, etc)
                s = scales[scale_idx] if scale_idx < len(scales) else "crore"
                cw.append(s)
                words = cw + words
            scale_idx += 1
            
        return " ".join(words).strip()

    def _digit_to_word(self, digit: str) -> str:
        dmap = {'0':'zero', '1':'one', '2':'two', '3':'three', '4':'four', '5':'five', '6':'six', '7':'seven', '8':'eight', '9':'nine'}
        return dmap.get(digit, digit)

    def can_handle(self, token: TTSToken, context: Optional[TokenContext]) -> bool:
        # Check if the token is a number or if the context is explicitly OTP/PHONE
        return bool(self.num_re.match(token.text.replace(",", ""))) or (context and context.type_name in ("OTP_PIN", "PHONE_NUMBER"))

    def normalize(self, token: TTSToken, context: Optional[TokenContext], locale: str) -> str:
        clean_text = token.text.replace(",", "")
        
        if context and context.type_name in ("OTP_PIN", "PHONE_NUMBER", "FLIGHT_NUMBER"):
            # Read digit-by-digit
            return " ".join([self._digit_to_word(c) for c in clean_text if c.isdigit()])
            
        # Standard natural reading
        try:
            return self._number_to_words(clean_text, locale)
        except ValueError:
            return token.text
