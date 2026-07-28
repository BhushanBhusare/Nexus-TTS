import re
from typing import Optional
from nexus_tts.types import TTSToken
from ..core import BaseNormalizationRule, TokenContext

class MeasurementRule(BaseNormalizationRule):
    name = "MeasurementRule"
    priority = 40
    supported_locales = ["any"]

    def __init__(self):
        # Maps unit symbols to spoken forms
        self.units = {
            "km": "kilometers", "kg": "kilograms", "cm": "centimeters",
            "mm": "millimeters", "mg": "milligrams", "ml": "milliliters",
            "sec": "seconds", "min": "minutes", "hr": "hours",
            "gb": "gigabytes", "mb": "megabytes", "kb": "kilobytes", "tb": "terabytes",
            "mhz": "megahertz", "ghz": "gigahertz", "hz": "hertz",
            "%": "percent"
        }
        self.unit_re = re.compile(r'^\d+(?:\.\d+)?(' + '|'.join(self.units.keys()) + r')$', re.IGNORECASE)

    def can_handle(self, token: TTSToken, context: Optional[TokenContext]) -> bool:
        if self.unit_re.match(token.text):
            return True
        if token.text.lower() in self.units and context and context.type_name == "MEASUREMENT_UNIT":
            return True
        return False

    def normalize(self, token: TTSToken, context: Optional[TokenContext], locale: str) -> str:
        # If it's a combined token like "15km"
        m = self.unit_re.match(token.text)
        if m:
            unit = m.group(1).lower()
            val = token.text[:m.start(1)]
            # We don't convert the number to words here to prevent double-processing,
            # but we separate them so the number rule handles it naturally, or we can just 
            # let the token remain split. For safety in a single pass, we expand it.
            return f"{val} {self.units[unit]}"
            
        # If it's an isolated unit like "km" (after a space)
        if token.text.lower() in self.units:
            return self.units[token.text.lower()]
            
        return token.text
