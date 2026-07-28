from typing import Dict, List, Optional, Any
from .types import PolicyContribution
import logging

logger = logging.getLogger("NexusTTS.RenderingRuleRegistry")

class RenderingRule:
    def __init__(self, name: str, priority: int):
        self.name = name
        self.priority = priority

    def evaluate(self, token: Any, context: Dict[str, Any]) -> Optional[PolicyContribution]:
        raise NotImplementedError

class RenderingRuleRegistry:
    def __init__(self):
        self._rules: List[RenderingRule] = []

    def register(self, rule: RenderingRule):
        self._rules.append(rule)
        # Sort rules by priority ascending so that lower priority rules execute first,
        # and higher priority rules overwrite them during the merge phase.
        self._rules.sort(key=lambda r: r.priority)

    def get_rules(self) -> List[RenderingRule]:
        return self._rules
