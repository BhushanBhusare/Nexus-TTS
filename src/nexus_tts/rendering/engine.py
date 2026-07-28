from typing import Dict, Any, List
from .types import RenderingPolicy, PolicyContribution
from .registry import RenderingRuleRegistry
import logging

logger = logging.getLogger("NexusTTS.RenderingPolicyEngine")

class RenderingPolicyEngine:
    def __init__(self, registry: RenderingRuleRegistry):
        self.registry = registry

    def process_token(self, token: Any, context: Dict[str, Any], debug: bool = False) -> RenderingPolicy:
        # Base default policy
        final_policy = RenderingPolicy()
        
        contributions: List[PolicyContribution] = []
        overrides: Dict[str, List[str]] = {} # Track which rule set which field for debugging

        # Rules are already sorted by priority ascending
        for rule in self.registry.get_rules():
            contribution = rule.evaluate(token, context)
            if contribution:
                contributions.append(contribution)
                
                # Merge into final_policy
                if contribution.pause_before is not None:
                    final_policy.pause_before = contribution.pause_before
                    overrides["pause_before"] = [contribution.rule_name, contribution.reason]
                if contribution.pause_after is not None:
                    final_policy.pause_after = contribution.pause_after
                    overrides["pause_after"] = [contribution.rule_name, contribution.reason]
                if contribution.speaking_rate is not None:
                    final_policy.speaking_rate = contribution.speaking_rate
                    overrides["speaking_rate"] = [contribution.rule_name, contribution.reason]
                if contribution.pitch_modifier is not None:
                    final_policy.pitch_modifier = contribution.pitch_modifier
                    overrides["pitch_modifier"] = [contribution.rule_name, contribution.reason]
                if contribution.energy_modifier is not None:
                    final_policy.energy_modifier = contribution.energy_modifier
                    overrides["energy_modifier"] = [contribution.rule_name, contribution.reason]
                if contribution.emphasis is not None:
                    final_policy.emphasis = contribution.emphasis
                    overrides["emphasis"] = [contribution.rule_name, contribution.reason]
                if contribution.speaking_style is not None:
                    final_policy.speaking_style = contribution.speaking_style
                    overrides["speaking_style"] = [contribution.rule_name, contribution.reason]
                if contribution.ending_behavior is not None:
                    final_policy.ending_behavior = contribution.ending_behavior
                    overrides["ending_behavior"] = [contribution.rule_name, contribution.reason]

        # Attach policy to token metadata
        token.metadata["rendering"] = final_policy

        if debug:
            logger.info(f"[RenderingPolicyEngine] Evaluating token: '{token.text}'")
            if contributions:
                rules_triggered = [c.rule_name for c in contributions]
                logger.info(f"[RenderingPolicyEngine] Triggered Rules: {rules_triggered}")
                for k, v in overrides.items():
                    logger.info(f"[RenderingPolicyEngine] Field Override -> {k}: Set by {v[0]} ({v[1]})")
            logger.info(f"[RenderingPolicyEngine] Final Policy: {final_policy}")

        return final_policy
