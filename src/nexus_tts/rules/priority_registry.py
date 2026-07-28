from dataclasses import dataclass
from typing import Dict, List, Optional
import logging

logger = logging.getLogger("NexusTTS.PriorityRegistry")

@dataclass
class RuleMetadata:
    rule_name: str
    token_type: str
    priority: int
    description: str
    enabled: bool = True

@dataclass
class Candidate:
    start_index: int
    end_index: int
    matched_text: str
    token_type: str
    rule_metadata: RuleMetadata
    
    @property
    def length(self) -> int:
        return self.end_index - self.start_index

    def overlaps_with(self, other: 'Candidate') -> bool:
        return not (self.end_index <= other.start_index or self.start_index >= other.end_index)

class PriorityRegistry:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(PriorityRegistry, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        self._rules: Dict[str, RuleMetadata] = {}
        
        # Registration of built-in context detection rules.
        # Higher priority value = higher precedence during conflict resolution.
        self.register(RuleMetadata("Scientific", "SCIENTIFIC", 100, "Scientific notation (e.g., 5e10)"))
        self.register(RuleMetadata("MathPower", "MATH_POWER", 90, "Mathematical powers (e.g., 10^6)"))
        self.register(RuleMetadata("Time", "TIME", 80, "Time formats (e.g., 12:30)"))
        self.register(RuleMetadata("Ratio", "RATIO", 70, "Ratios (e.g., 16:9)"))
        self.register(RuleMetadata("Version", "VERSION", 60, "Software versions (e.g., v1.2.3)"))
        self.register(RuleMetadata("Decimal", "DECIMAL", 50, "Decimal numbers (e.g., 3.14)"))

    def register(self, rule: RuleMetadata):
        self._rules[rule.token_type] = rule

    def get_rule(self, token_type: str) -> Optional[RuleMetadata]:
        return self._rules.get(token_type)

    def resolve_conflicts(self, candidates: List[Candidate], debug: bool = False) -> List[Candidate]:
        """
        Resolves conflicts among overlapping candidates based on strict priority rules.
        Selection order:
        1. Highest priority wins.
        2. If priorities are equal: Earlier start index wins.
        3. If start index is equal: Longer match wins.
        4. If still equal: Preserve deterministic registration order.
        """
        # Sort candidates to ensure deterministic selection when building the final list.
        # Sorting order:
        # - priority (descending, so -x.priority)
        # - start_index (ascending)
        # - length (descending, so -length)
        
        sorted_candidates = sorted(
            candidates,
            key=lambda c: (-c.rule_metadata.priority, c.start_index, -c.length)
        )
        
        winners = []
        rejected = []
        
        for candidate in sorted_candidates:
            # Check if this candidate overlaps with any already selected winner
            overlap = False
            for winner in winners:
                if candidate.overlaps_with(winner):
                    overlap = True
                    break
            
            if not overlap:
                winners.append(candidate)
            else:
                rejected.append(candidate)
                
        # If debug mode is on, log the detailed resolution process for conflicting elements.
        if debug and rejected:
            for rej in rejected:
                # Find the winner that rejected this candidate
                winning_cand = next((w for w in winners if w.overlaps_with(rej)), None)
                if winning_cand:
                    logger.info(
                        f"[Priority Engine] Conflict resolved for text '{rej.matched_text}' at [{rej.start_index}:{rej.end_index}]. "
                        f"Winner: {winning_cand.rule_metadata.rule_name} (Priority {winning_cand.rule_metadata.priority}). "
                        f"Rejected: {rej.rule_metadata.rule_name} (Priority {rej.rule_metadata.priority}). "
                        f"Reason: Highest Priority / Deterministic Tie-Break."
                    )
        
        # Sort winners by start_index so they appear in sequential string order for pipeline splitting
        return sorted(winners, key=lambda c: c.start_index)
