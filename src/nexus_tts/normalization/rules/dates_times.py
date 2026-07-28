import re
from typing import Optional
from nexus_tts.types import TTSToken
from ..core import BaseNormalizationRule, TokenContext

class DateTimeRule(BaseNormalizationRule):
    name = "DateTimeRule"
    priority = 60
    supported_locales = ["any"]

    def __init__(self):
        self.date_re = re.compile(r'^(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?$')
        self.time_re = re.compile(r'^(\d{1,2}):(\d{2})$')
        self.months = ["", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
        self.ordinals = ["", "first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth", "eleventh", "twelfth", "thirteenth", "fourteenth", "fifteenth", "sixteenth", "seventeenth", "eighteenth", "nineteenth", "twentieth", "twenty-first", "twenty-second", "twenty-third", "twenty-fourth", "twenty-fifth", "twenty-sixth", "twenty-seventh", "twenty-eighth", "twenty-ninth", "thirtieth", "thirty-first"]

    def can_handle(self, token: TTSToken, context: Optional[TokenContext]) -> bool:
        return bool(self.date_re.match(token.text) or self.time_re.match(token.text))

    def normalize(self, token: TTSToken, context: Optional[TokenContext], locale: str) -> str:
        d_match = self.date_re.match(token.text)
        if d_match:
            d, m, y = d_match.groups()
            d, m = int(d), int(m)
            
            # Very basic DD/MM/YYYY vs MM/DD/YYYY heuristic based on locale
            if locale == "en-US":
                if m > 12 and d <= 12:
                    m, d = d, m # Swap if apparently MM/DD
            
            if 1 <= m <= 12 and 1 <= d <= 31:
                month_str = self.months[m]
                day_str = self.ordinals[d] if d < len(self.ordinals) else str(d)
                
                res = f"{day_str} {month_str}"
                if y:
                    y_int = int(y)
                    # "1995" -> nineteen ninety-five, "2026" -> twenty twenty-six
                    if 1900 <= y_int <= 2099:
                        from .numbers import NumberRule
                        nr = NumberRule()
                        p1 = nr._convert_integer(int(y[:2]), locale)
                        p2 = nr._convert_integer(int(y[2:]), locale) if int(y[2:]) > 0 else "hundred"
                        res += f" {p1} {p2}"
                    else:
                        from .numbers import NumberRule
                        res += f" {NumberRule()._convert_integer(y_int, locale)}"
                return res
                
        t_match = self.time_re.match(token.text)
        if t_match:
            h, m = t_match.groups()
            h, m = int(h), int(m)
            if 0 <= h <= 23 and 0 <= m <= 59:
                from .numbers import NumberRule
                nr = NumberRule()
                h_str = nr._convert_integer(h, locale)
                if m == 0:
                    return f"{h_str} o'clock"
                
                m_str = nr._convert_integer(m, locale)
                if m < 10:
                    return f"{h_str} oh {m_str}"
                return f"{h_str} {m_str}"
                
        return token.text
