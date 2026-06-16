import numpy as np
from scipy import stats
from typing import Dict, List, Tuple, Optional

class MemberSegmentation:
    """
    Persuadability segmentation for targeted steering interventions.
    Classifies members by their likelihood to respond to different
    nudge types based on historical behavior, demographics,
    and engagement patterns.
    """
    
    def __init__(self):
        self.segments = {
            "cost_sensitive": {
                "description": "Responds to financial incentives and cost comparisons",
                "primary_channel": "email",
                "optimal_nudge_principle": "attractive",
                "expected_response_rate": 0.18
            },
            "quality_focused": {
                "description": "Responds to quality ratings and clinical outcomes data",
                "primary_channel": "member_portal",
                "optimal_nudge_principle": "social",
                "expected_response_rate": 0.14
            },
            "convenience_driven": {
                "description": "Responds to ease of access and time savings",
                "primary_channel": "sms",
                "optimal_nudge_principle": "easy",
                "expected_response_rate": 0.22
            },
            "passive": {
                "description": "Responds to defaults and requires minimal effort to switch",
                "primary_channel": "member_portal",
                "optimal_nudge_principle": "easy",
                "expected_response_rate": 0.25
            },
            "engaged_advocate": {
                "description": "Actively researches providers and shares feedback",
                "primary_channel": "email",
                "optimal_nudge_principle": "social",
                "expected_response_rate": 0.10
            },
            "chronic_high_utilizer": {
                "description": "Frequent healthcare user, relationship-driven decisions",
                "primary_channel": "call_center",
                "optimal_nudge_principle": "timely",
                "expected_response_rate": 0.12
            }
        }
    
    def segment_member(
        self,
        member_data: Dict
    ) -> Dict:
        scores = {}
        
        cost_sensitivity = (
            (1.0 if member_data.get("has_hdhp", False) else 0.0) * 0.3 +
            (1.0 if member_data.get("has_hsa", False) else 0.0) * 0.2 +
            (min(1.0, member_data.get("prior_cost_shopping", 0)) * 0.3) +
            (1.0 if member_data.get("income_bracket", "medium") == "low" else 0.0) * 0.2
        )
        scores["cost_sensitive"] = cost_sensitivity
        
        quality_focus = (
            (min(1.0, member_data.get("portal_quality_views", 0) / 5) * 0.35) +
            (1.0 if member_data.get("education_level", "some_college") in ["bachelors", "graduate"] else 0.0) * 0.2 +
            (min(1.0, member_data.get("provider_comparison_views", 0) / 3) * 0.25) +
            (1.0 if member_data.get("chronic_conditions", 0) > 0 else 0.0) * 0.2
        )
        scores["quality_focused"] = quality_focus
        
        convenience = (
            (1.0 if member_data.get("mobile_app_user", False) else 0.0) * 0.3 +
            (min(1.0, member_data.get("telehealth_usage", 0) / 3) * 0.3) +
            (1.0 if member_data.get("age", 45) < 40 else 0.0) * 0.2 +
            (1.0 if member_data.get("appointment_reschedule_rate", 0) > 0.3 else 0.0) * 0.2
        )
        scores["convenience_driven"] = convenience
        
        passive = (
            (1.0 if member_data.get("portal_logins", 12) < 3 else 0.0) * 0.4 +
            (1.0 if member_data.get("engagement_score", 0.5) < 0.3 else 0.0) * 0.3 +
            (1.0 if member_data.get("prior_provider_changes", 0) == 0 else 0.0) * 0.3
        )
        scores["passive"] = passive
        
        engaged = (
            (min(1.0, member_data.get("portal_logins", 0) / 24) * 0.3) +
            (min(1.0, member_data.get("satisfaction_surveys_completed", 0) / 3) * 0.3) +
            (1.0 if member_data.get("has_pcp", False) else 0.0) * 0.2 +
            (1.0 if member_data.get("preventive_care_current", False) else 0.0) * 0.2
        )
        scores["engaged_advocate"] = engaged
        
        chronic = (
            (1.0 if member_data.get("chronic_conditions", 0) >= 2 else 0.0) * 0.4 +
            (min(1.0, member_data.get("annual_visits", 0) / 12) * 0.3) +
            (1.0 if member_data.get("specialist_count", 0) >= 2 else 0.0) * 0.3
        )
        scores["chronic_high_utilizer"] = chronic
        
        primary_segment = max(scores, key=scores.get)
        primary_score = scores[primary_segment]
        
        secondary_segments = sorted(
            [(k, v) for k, v in scores.items() if k != primary_segment],
            key=lambda x: x[1],
            reverse=True
        )[:2]
        
        return {
            "member_id": member_data.get("member_id"),
            "primary_segment": primary_segment,
            "primary_score": float(primary_score),
            "secondary_segments": [(s, float(v)) for s, v in secondary_segments],
            "all_scores": {k: float(v) for k, v in scores.items()},
            "segment_confidence": "high" if primary_score > 0.6 else "moderate" if primary_score > 0.4 else "low"
        }
    
    def segment_distribution(self, members: List[Dict]) -> Dict:
        segment_counts = {seg: 0 for seg in self.segments}
        
        for member in members:
            result = self.segment_member(member)
            segment_counts[result["primary_segment"]] += 1
        
        total = len(members)
        
        return {
            "total_members": total,
            "segment_distribution": {k: v for k, v in segment_counts.items()},
            "segment_percentages": {k: float(v/total*100) for k, v in segment_counts.items()},
            "largest_segment": max(segment_counts, key=segment_counts.get),
            "n_segments_with_members": sum(1 for v in segment_counts.values() if v > 0)
        }
    
    def recommend_channel_mix(self, segment_distribution: Dict) -> Dict:
        channel_weights = {"email": 0.0, "sms": 0.0, "member_portal": 0.0, "push_notification": 0.0, "call_center": 0.0}
        
        channel_preferences = {
            "cost_sensitive": {"email": 0.5, "sms": 0.3, "member_portal": 0.2},
            "quality_focused": {"member_portal": 0.6, "email": 0.3, "sms": 0.1},
            "convenience_driven": {"sms": 0.5, "push_notification": 0.3, "email": 0.2},
            "passive": {"member_portal": 0.4, "email": 0.4, "sms": 0.2},
            "engaged_advocate": {"email": 0.5, "member_portal": 0.3, "sms": 0.2},
            "chronic_high_utilizer": {"call_center": 0.5, "email": 0.3, "member_portal": 0.2}
        }
        
        total = sum(segment_distribution.values())
        
        for segment, count in segment_distribution.items():
            weight = count / max(total, 1)
            for channel, pref in channel_preferences.get(segment, {}).items():
                channel_weights[channel] += weight * pref
        
        total_weight = sum(channel_weights.values())
        normalized = {k: float(v/total_weight) for k, v in channel_weights.items()} if total_weight > 0 else channel_weights
        
        return {
            "recommended_channel_mix": normalized,
            "primary_channel": max(normalized, key=normalized.get),
            "channels_to_deprecate": [k for k, v in normalized.items() if v < 0.05]
        }
