import re
from typing import Optional
from nexus_tts.types import TTSToken
from ..core import BaseNormalizationRule, TokenContext

class InternetRule(BaseNormalizationRule):
    name = "InternetRule"
    priority = 70
    supported_locales = ["any"]

    def __init__(self):
        self.email_re = re.compile(r'^([a-zA-Z0-9_.+-]+)@([a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+)$')
        self.url_re = re.compile(r'^(?:https?://)?(?:www\.)?([a-zA-Z0-9-]+\.[a-zA-Z]{2,}(?:/[^\s]*)?)$', re.IGNORECASE)
        self.ip_re = re.compile(r'^(?:\d{1,3}\.){3}\d{1,3}$')
        
    def can_handle(self, token: TTSToken, context: Optional[TokenContext]) -> bool:
        return bool(self.email_re.match(token.text) or 
                    self.url_re.match(token.text) or 
                    self.ip_re.match(token.text))

    def normalize(self, token: TTSToken, context: Optional[TokenContext], locale: str) -> str:
        # IP Address
        if self.ip_re.match(token.text):
            return " dot ".join([" ".join(list(part)) for part in token.text.split(".")])

        # Email
        email_match = self.email_re.match(token.text)
        if email_match:
            user, domain = email_match.groups()
            user_spoken = user.replace(".", " dot ")
            domain_spoken = domain.replace(".", " dot ")
            return f"{user_spoken} at {domain_spoken}"
            
        # URL
        url_match = self.url_re.match(token.text)
        if url_match:
            domain_path = url_match.group(1)
            return domain_path.replace(".", " dot ").replace("/", " slash ")
            
        return token.text
