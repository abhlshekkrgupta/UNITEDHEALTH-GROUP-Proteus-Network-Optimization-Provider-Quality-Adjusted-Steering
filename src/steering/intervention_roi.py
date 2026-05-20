import numpy as np
from typing import Dict, List, Tuple, Optional

class InterventionROI:
    """
    Nudge intervention ROI calculator for steering programs.
    Measures the financial return of behavioral interventions
    by comparing incremental provider switches against
    intervention costs and quality-adjusted savings.
    """
    
    def __init__(self):
        self.intervention_history = []
        self.baseline_switch_rate = 0.03
    
    def calculate_roi(
        self,
        n_members_targeted: int,
        n_members_switched: int,
        avg_savings_per_switch: float,
        total_intervention_cost: float,
        quality_improvement_pct: float = 0.0
    ) -> Dict:
        baseline_switches = n_members_targeted * self.baseline_switch_rate
        incremental_switches = max(0, n_members_switched - baseline_switches)
        
        gross_savings = incremental_switches * avg_savings_per_switch
        net_savings = gross_savings - total_intervention_cost
        
        roi = net_savings / max(total_intervention_cost, 0.01)
        payback_multiple = gross_savings / max(total_intervention_cost, 0.01)
        
        cost_per_incremental_switch = total_intervention_cost / max(incremental_switches, 1)
        
        quality_adjusted_savings = gross_savings * (1 + quality_improvement_pct)
        quality_adjusted_roi = (quality_adjusted_savings - total_intervention_cost) / max(total_intervention_cost, 0.01)
        
        return {
            "members_targeted": n_members_targeted,
            "members_switched": n_members_switched,
            "baseline_expected_switches": float(baseline_switches),
            "incremental_switches": float(incremental_switches),
            "gross_savings": float(gross_savings),
            "total_cost": float(total_intervention_cost),
            "net_savings": float(net_savings),
            "roi": float(roi),
            "payback_multiple": float(payback_multiple),
            "cost_per_incremental_switch": float(cost_per_incremental_switch),
            "quality_adjusted_roi": float(quality_adjusted_roi),
            "positive_roi": net_savings > 0
        }
    
    def compare_interventions(
        self,
        interventions: List[Dict]
    ) -> Dict:
        results = []
        
        for intervention in interventions:
            roi_result = self.calculate_roi(
                n_members_targeted=intervention.get("n_targeted", 0),
                n_members_switched=intervention.get("n_switched", 0),
                avg_savings_per_switch=intervention.get("avg_savings", 0),
                total_intervention_cost=intervention.get("cost", 0),
                quality_improvement_pct=intervention.get("quality_improvement", 0)
            )
            
            results.append({
                "intervention_name": intervention.get("name", "unknown"),
                "roi_result": roi_result
            })
        
        results.sort(key=lambda x: x["roi_result"]["roi"], reverse=True)
        
        best = results[0] if results else None
        worst = results[-1] if results else None
        avg_roi = np.mean([r["roi_result"]["roi"] for r in results]) if results else 0
        
        return {
            "intervention_count": len(results),
            "ranked_interventions": results,
            "best_performer": best,
            "worst_performer": worst,
            "average_roi": float(avg_roi),
            "positive_roi_count": sum(1 for r in results if r["roi_result"]["positive_roi"])
        }
    
    def project_annual_impact(
        self,
        pilot_roi: Dict,
        scale_factor: float,
        annual_member_touchpoints: int = 4
    ) -> Dict:
        scaled_targeted = int(pilot_roi["members_targeted"] * scale_factor)
        scaled_switched = int(pilot_roi["incremental_switches"] * scale_factor * annual_member_touchpoints)
        scaled_cost = pilot_roi["total_cost"] * scale_factor * annual_member_touchpoints * 0.7
        scaled_savings = scaled_switched * (pilot_roi["gross_savings"] / max(pilot_roi["incremental_switches"], 1))
        
        annual_roi = (scaled_savings - scaled_cost) / max(scaled_cost, 0.01)
        
        return {
            "pilot_roi": pilot_roi["roi"],
            "scale_factor": scale_factor,
            "annual_members_targeted": scaled_targeted,
            "annual_incremental_switches": scaled_switched,
            "annual_program_cost": float(scaled_cost),
            "annual_gross_savings": float(scaled_savings),
            "annual_net_savings": float(scaled_savings - scaled_cost),
            "projected_annual_roi": float(annual_roi),
            "breakeven_scale": float(pilot_roi["total_cost"] / max(pilot_roi["gross_savings"] - pilot_roi["total_cost"], 0.01))
        }
    
    def sensitivity_analysis(
        self,
        base_params: Dict,
        sensitivity_variables: Dict[str, Tuple[float, float]]
    ) -> Dict:
        base_roi = self.calculate_roi(**base_params)
        
        sensitivity_results = {}
        
        for var_name, (low_val, high_val) in sensitivity_variables.items():
            low_params = base_params.copy()
            low_params[var_name] = low_val
            low_roi = self.calculate_roi(**low_params)
            
            high_params = base_params.copy()
            high_params[var_name] = high_val
            high_roi = self.calculate_roi(**high_params)
            
            roi_swing = high_roi["roi"] - low_roi["roi"]
            
            sensitivity_results[var_name] = {
                "low_value": low_val,
                "high_value": high_val,
                "low_roi": low_roi["roi"],
                "high_roi": high_roi["roi"],
                "roi_swing": float(roi_swing),
                "elasticity": float(roi_swing / base_roi["roi"]) if base_roi["roi"] != 0 else 0
            }
        
        most_sensitive = max(sensitivity_results, key=lambda k: abs(sensitivity_results[k]["elasticity"]))
        
        return {
            "base_case_roi": base_roi["roi"],
            "sensitivity_results": sensitivity_results,
            "most_sensitive_variable": most_sensitive,
            "robust_to_uncertainty": all(abs(v["elasticity"]) < 2.0 for v in sensitivity_results.values())
        }
