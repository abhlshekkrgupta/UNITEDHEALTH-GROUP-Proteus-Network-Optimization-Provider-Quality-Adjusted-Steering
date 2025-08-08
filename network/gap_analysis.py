import numpy as np
from typing import Dict, List, Tuple, Optional
from collections import defaultdict

class GapAnalysis:
    """
    Network gap identification and opportunity assessment.
    Identifies geographic areas, specialty types, and member
    segments where network expansion would yield the highest
    quality improvement and cost reduction.
    """
    
    def __init__(self):
        self.market_data = {}
        self.gap_thresholds = {
            "critical_shortage": 0.5,
            "moderate_shortage": 0.75,
            "adequate": 1.0
        }
    
    def analyze_geographic_gaps(
        self,
        member_density: np.ndarray,
        provider_density: np.ndarray,
        geographic_zones: List[str],
        specialty: str
    ) -> Dict:
        provider_to_member_ratio = np.zeros(len(geographic_zones))
        
        for i in range(len(geographic_zones)):
            if member_density[i] > 0:
                provider_to_member_ratio[i] = provider_density[i] / member_density[i]
        
        expected_ratio = np.percentile(provider_to_member_ratio[provider_to_member_ratio > 0], 50) if np.any(provider_to_member_ratio > 0) else 0.01
        
        gaps = []
        for i, zone in enumerate(geographic_zones):
            if member_density[i] == 0:
                continue
            
            ratio_vs_expected = provider_to_member_ratio[i] / expected_ratio if expected_ratio > 0 else 0
            
            if ratio_vs_expected < self.gap_thresholds["critical_shortage"]:
                severity = "critical"
            elif ratio_vs_expected < self.gap_thresholds["moderate_shortage"]:
                severity = "moderate"
            else:
                severity = "adequate"
            
            if severity != "adequate":
                providers_needed = max(1, int(member_density[i] * expected_ratio - provider_density[i]))
                
                gaps.append({
                    "zone": zone,
                    "severity": severity,
                    "member_count": int(member_density[i]),
                    "current_providers": int(provider_density[i]),
                    "providers_needed": providers_needed,
                    "ratio_vs_expected": float(ratio_vs_expected),
                    "specialty": specialty
                })
        
        gaps.sort(key=lambda x: x["providers_needed"], reverse=True)
        
        return {
            "specialty": specialty,
            "n_zones_analyzed": len(geographic_zones),
            "n_gap_zones": len(gaps),
            "critical_gaps": [g for g in gaps if g["severity"] == "critical"],
            "moderate_gaps": [g for g in gaps if g["severity"] == "moderate"],
            "total_providers_needed": sum(g["providers_needed"] for g in gaps),
            "top_gaps": gaps[:10]
        }
    
    def analyze_specialty_gaps(
        self,
        member_demand: Dict[str, int],
        provider_supply: Dict[str, int],
        market_benchmarks: Dict[str, float]
    ) -> Dict:
        specialty_gaps = []
        
        for specialty, demand in member_demand.items():
            supply = provider_supply.get(specialty, 0)
            benchmark_ratio = market_benchmarks.get(specialty, 0.001)
            
            current_ratio = supply / max(demand, 1)
            gap_ratio = current_ratio / benchmark_ratio if benchmark_ratio > 0 else 0
            
            if gap_ratio < self.gap_thresholds["moderate_shortage"]:
                providers_needed = max(1, int(demand * benchmark_ratio - supply))
                
                estimated_impact = self._estimate_gap_impact(
                    demand, supply, providers_needed, specialty
                )
                
                specialty_gaps.append({
                    "specialty": specialty,
                    "member_demand": demand,
                    "current_supply": supply,
                    "benchmark_supply": int(demand * benchmark_ratio),
                    "providers_needed": providers_needed,
                    "gap_ratio": float(gap_ratio),
                    "estimated_annual_impact": estimated_impact
                })
        
        specialty_gaps.sort(key=lambda x: x["estimated_annual_impact"], reverse=True)
        
        return {
            "specialty_gaps": specialty_gaps,
            "total_specialties_analyzed": len(member_demand),
            "specialties_with_gaps": len(specialty_gaps),
            "total_providers_needed": sum(g["providers_needed"] for g in specialty_gaps),
            "top_opportunities": specialty_gaps[:5]
        }
    
    def _estimate_gap_impact(
        self,
        demand: int,
        supply: int,
        providers_needed: int,
        specialty: str
    ) -> float:
        avg_cost_per_member = {
            "primary_care": 1200,
            "cardiology": 8500,
            "oncology": 35000,
            "orthopedics": 7200,
            "psychiatry": 4800,
            "endocrinology": 6200
        }
        
        base_cost = avg_cost_per_member.get(specialty, 5000)
        
        underserved_members = max(0, demand - supply * 500)
        savings_per_member = base_cost * 0.10
        
        return underserved_members * savings_per_member
    
    def analyze_quality_gaps(
        self,
        provider_quality_scores: Dict[str, float],
        quality_threshold: float = 70.0,
        specialty: Optional[str] = None
    ) -> Dict:
        providers_below = []
        providers_above = []
        
        for provider_id, score in provider_quality_scores.items():
            if score < quality_threshold:
                providers_below.append({
                    "provider_id": provider_id,
                    "quality_score": score,
                    "gap_to_threshold": quality_threshold - score,
                    "severity": "critical" if score < quality_threshold - 20 else "moderate"
                })
            else:
                providers_above.append({
                    "provider_id": provider_id,
                    "quality_score": score
                })
        
        providers_below.sort(key=lambda x: x["gap_to_threshold"], reverse=True)
        
        n_total = len(provider_quality_scores)
        n_below = len(providers_below)
        
        return {
            "specialty": specialty or "all",
            "quality_threshold": quality_threshold,
            "total_providers": n_total,
            "providers_below_threshold": n_below,
            "pct_below_threshold": float(n_below / max(n_total, 1) * 100),
            "critical_quality_gaps": [p for p in providers_below if p["severity"] == "critical"],
            "average_gap": float(np.mean([p["gap_to_threshold"] for p in providers_below])) if providers_below else 0,
            "top_quality_deficiencies": providers_below[:10]
        }
    
    def prioritize_network_investments(
        self,
        geographic_gaps: Dict,
        specialty_gaps: Dict,
        quality_gaps: Dict,
        budget_constraint: float
    ) -> Dict:
        all_opportunities = []
        
        for gap in geographic_gaps.get("top_gaps", []):
            all_opportunities.append({
                "type": "geographic",
                "specialty": gap["specialty"],
                "zone": gap["zone"],
                "providers_needed": gap["providers_needed"],
                "estimated_cost": gap["providers_needed"] * 150000,
                "estimated_annual_savings": gap["providers_needed"] * 50000,
                "priority": gap["severity"]
            })
        
        for gap in specialty_gaps.get("specialty_gaps", []):
            all_opportunities.append({
                "type": "specialty_expansion",
                "specialty": gap["specialty"],
                "zone": "all",
                "providers_needed": gap["providers_needed"],
                "estimated_cost": gap["providers_needed"] * 180000,
                "estimated_annual_savings": gap["estimated_annual_impact"],
                "priority": "moderate"
            })
        
        all_opportunities.sort(
            key=lambda x: x["estimated_annual_savings"] / max(x["estimated_cost"], 1),
            reverse=True
        )
        
        selected = []
        cumulative_cost = 0
        
        for opportunity in all_opportunities:
            if cumulative_cost + opportunity["estimated_cost"] <= budget_constraint:
                selected.append(opportunity)
                cumulative_cost += opportunity["estimated_cost"]
        
        total_savings = sum(o["estimated_annual_savings"] for o in selected)
        
        return {
            "budget_constraint": budget_constraint,
            "total_opportunities": len(all_opportunities),
            "selected_investments": len(selected),
            "cumulative_cost": float(cumulative_cost),
            "budget_utilization_pct": float(cumulative_cost / budget_constraint * 100) if budget_constraint > 0 else 0,
            "projected_annual_savings": float(total_savings),
            "roi": float(total_savings / max(cumulative_cost, 1)),
            "investment_plan": selected
        }
