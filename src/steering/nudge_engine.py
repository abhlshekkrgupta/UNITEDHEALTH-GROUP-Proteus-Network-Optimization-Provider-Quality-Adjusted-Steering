import numpy as np
from typing import Dict, List, Tuple, Optional
from enum import Enum

class EASTFramework:
    """
    Behavioral intervention designer based on EAST framework.
    Easy, Attractive, Social, Timely — the four principles
    from the Behavioural Insights Team for designing
    effective nudges that steer without mandating.
    """
    
    EASY = "easy"
    ATTRACTIVE = "attractive"
    SOCIAL = "social"
    TIMELY = "timely"
    
    def __init__(self):
        self.nudge_templates = self._load_templates()
        self.effectiveness_scores = {}
    
    def _load_templates(self) -> Dict:
        return {
            "provider_comparison_card": {
                "principle": self.EASY,
                "description": "Side-by-side quality and cost comparison for top 3 providers",
                "expected_lift": 0.12,
                "cost_per_nudge": 0.15,
                "channels": ["member_portal", "email", "sms"]
            },
            "cost_savings_calculator": {
                "principle": self.ATTRACTIVE,
                "description": "Personalized out-of-pocket savings estimate for choosing preferred provider",
                "expected_lift": 0.18,
                "cost_per_nudge": 0.25,
                "channels": ["member_portal", "email"]
            },
            "peer_comparison": {
                "principle": self.SOCIAL,
                "description": "Most members like you chose Dr. X for this procedure",
                "expected_lift": 0.09,
                "cost_per_nudge": 0.10,
                "channels": ["member_portal", "sms"]
            },
            "appointment_reminder_with_alternative": {
                "principle": self.TIMELY,
                "description": "Your appointment is in 3 days. Did you know Dr. Y has availability and is top-rated?",
                "expected_lift": 0.14,
                "cost_per_nudge": 0.12,
                "channels": ["sms", "push_notification"]
            },
            "default_provider_selection": {
                "principle": self.EASY,
                "description": "Pre-select highest-quality in-network provider as default option",
                "expected_lift": 0.22,
                "cost_per_nudge": 0.05,
                "channels": ["member_portal", "call_center"]
            },
            "quality_badge_highlight": {
                "principle": self.ATTRACTIVE,
                "description": "Visually highlight top-quality providers with trust badges",
                "expected_lift": 0.11,
                "cost_per_nudge": 0.08,
                "channels": ["member_portal", "provider_directory"]
            },
            "social_norm_message": {
                "principle": self.SOCIAL,
                "description": "85% of members in your plan choose high-quality rated providers",
                "expected_lift": 0.07,
                "cost_per_nudge": 0.05,
                "channels": ["email", "member_portal"]
            },
            "pre_procedure_nudge": {
                "principle": self.TIMELY,
                "description": "Before scheduling, review your quality-matched provider options",
                "expected_lift": 0.16,
                "cost_per_nudge": 0.20,
                "channels": ["member_portal", "email", "sms"]
            }
        }
    
    def design_nudge(
        self,
        member_id: str,
        member_segment: str,
        current_provider_tier: str,
        target_provider_tier: str,
        procedure_type: str,
        potential_savings: float
    ) -> Dict:
        candidate_nudges = []
        
        for nudge_name, template in self.nudge_templates.items():
            relevance_score = self._compute_relevance(
                member_segment, template, procedure_type, potential_savings
            )
            
            if relevance_score > 0.5:
                candidate_nudges.append({
                    "nudge_type": nudge_name,
                    "relevance_score": relevance_score,
                    "expected_lift": template["expected_lift"],
                    "cost": template["cost_per_nudge"],
                    "channels": template["channels"],
                    "principle": template["principle"]
                })
        
        candidate_nudges.sort(key=lambda x: x["relevance_score"] * x["expected_lift"] / max(x["cost"], 0.01), reverse=True)
        
        selected_nudge = candidate_nudges[0] if candidate_nudges else None
        
        return {
            "member_id": member_id,
            "segment": member_segment,
            "current_tier": current_provider_tier,
            "target_tier": target_provider_tier,
            "selected_nudge": selected_nudge,
            "alternative_nudges": candidate_nudges[1:4] if len(candidate_nudges) > 1 else [],
            "estimated_roi": self._estimate_nudge_roi(selected_nudge, potential_savings) if selected_nudge else 0
        }
    
    def _compute_relevance(
        self,
        segment: str,
        template: Dict,
        procedure_type: str,
        savings: float
    ) -> float:
        relevance = 0.5
        
        if segment == "cost_sensitive" and template["principle"] in [self.EASY, self.ATTRACTIVE]:
            relevance += 0.3
        elif segment == "quality_focused" and template["principle"] == self.SOCIAL:
            relevance += 0.2
        elif segment == "convenience_driven" and template["principle"] == self.EASY:
            relevance += 0.25
        elif segment == "passive" and template["principle"] == self.EASY:
            relevance += 0.35
        
        if savings > 500:
            relevance += 0.2
        if procedure_type in ["elective_surgery", "imaging", "specialist_visit"]:
            relevance += 0.15
        
        return min(1.0, relevance)
    
    def _estimate_nudge_roi(self, nudge: Optional[Dict], potential_savings: float) -> float:
        if nudge is None:
            return 0.0
        
        expected_benefit = potential_savings * nudge["expected_lift"]
        cost = nudge["cost"]
        
        return expected_benefit / max(cost, 0.01)
    
    def generate_nudge_content(
        self,
        nudge_type: str,
        member_name: str,
        current_provider: str,
        target_provider: str,
        savings_amount: float,
        quality_differential: float
    ) -> Dict:
        templates = {
            "provider_comparison_card": f"{member_name}, here is a comparison of your options for this procedure. {target_provider} is rated {quality_differential:.0f}% higher in quality and could save you ${savings_amount:.0f}.",
            "cost_savings_calculator": f"Based on your plan, choosing {target_provider} instead of {current_provider} would reduce your out-of-pocket cost by approximately ${savings_amount:.0f}.",
            "peer_comparison": f"Members like you who chose {target_provider} for this procedure reported 95% satisfaction. Join them.",
            "appointment_reminder_with_alternative": f"Your appointment is approaching. {target_provider} has availability this week and is rated {quality_differential:.0f}% higher in quality outcomes.",
            "default_provider_selection": f"{target_provider} has been pre-selected based on quality ratings and your plan benefits. You can change this selection at any time.",
            "quality_badge_highlight": f"{target_provider} holds the Quality Excellence designation for superior outcomes in this procedure type.",
            "social_norm_message": f"85% of members in your health plan choose quality-rated providers like {target_provider}. Make the informed choice.",
            "pre_procedure_nudge": f"Before you schedule, consider {target_provider}. Higher quality ratings and an estimated ${savings_amount:.0f} in savings."
        }
        
        content = templates.get(nudge_type, "Consider switching to a higher-quality, lower-cost provider for your upcoming procedure.")
        
        return {
            "nudge_type": nudge_type,
            "content": content,
            "target_provider": target_provider,
            "estimated_savings": savings_amount,
            "quality_improvement": quality_differential
        }
