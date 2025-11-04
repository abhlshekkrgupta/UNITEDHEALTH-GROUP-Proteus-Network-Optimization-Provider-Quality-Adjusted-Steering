import numpy as np
from typing import Dict, List, Tuple, Optional

class SiteOfServiceOptimizer:
    """
    Optimizes site of service selection across hospital outpatient,
    ambulatory surgery center, physician office, and telehealth.
    Identifies procedures that can safely migrate to lower-cost
    settings without compromising quality outcomes.
    """
    
    def __init__(self):
        self.site_costs = {
            "inpatient_hospital": 1.0,
            "hospital_outpatient": 0.65,
            "ambulatory_surgery_center": 0.45,
            "physician_office": 0.25,
            "telehealth": 0.10,
            "home_based": 0.15,
            "urgent_care": 0.30
        }
        
        self.quality_thresholds = {
            "inpatient_hospital": 1.0,
            "hospital_outpatient": 0.95,
            "ambulatory_surgery_center": 0.92,
            "physician_office": 0.88,
            "telehealth": 0.85
        }
    
    def compute_migration_opportunity(
        self,
        procedure_code: str,
        current_site_distribution: Dict[str, float],
        allowed_sites: List[str],
        clinical_exclusions: List[str]
    ) -> Dict:
        current_blended_cost = sum(
            self.site_costs.get(site, 0.5) * fraction
            for site, fraction in current_site_distribution.items()
            if site not in clinical_exclusions
        )
        
        migration_options = []
        
        for target_site in allowed_sites:
            if target_site in clinical_exclusions:
                continue
            
            eligible_fraction = sum(
                fraction for site, fraction in current_site_distribution.items()
                if site != target_site and site not in clinical_exclusions
            )
            
            if eligible_fraction <= 0:
                continue
            
            migratable_fraction = eligible_fraction * 0.60
            
            target_cost = self.site_costs.get(target_site, 0.5)
            
            savings_per_case = current_blended_cost - target_cost
            
            if savings_per_case > 0 and self.quality_thresholds.get(target_site, 0.8) >= 0.88:
                migration_options.append({
                    "target_site": target_site,
                    "migratable_fraction": float(migratable_fraction),
                    "cost_savings_per_case_pct": float(savings_per_case * 100),
                    "quality_threshold_met": True,
                    "estimated_annual_savings_pct": float(migratable_fraction * savings_per_case * 100)
                })
        
        best_option = max(migration_options, key=lambda x: x["estimated_annual_savings_pct"]) if migration_options else None
        
        return {
            "procedure": procedure_code,
            "current_blended_cost_multiplier": float(current_blended_cost),
            "migration_options": sorted(migration_options, key=lambda x: x["estimated_annual_savings_pct"], reverse=True),
            "best_migration_opportunity": best_option,
            "total_savings_opportunity_pct": float(sum(o["estimated_annual_savings_pct"] for o in migration_options))
        }
    
    def assess_site_safety(
        self,
        procedure_code: str,
        target_site: str,
        historical_complications: Dict[str, float]
    ) -> Dict:
        complication_rates = {
            "inpatient_hospital": historical_complications.get("inpatient_hospital", 0.02),
            "hospital_outpatient": historical_complications.get("hospital_outpatient", 0.018),
            "ambulatory_surgery_center": historical_complications.get("ambulatory_surgery_center", 0.015),
            "physician_office": historical_complications.get("physician_office", 0.012)
        }
        
        target_rate = complication_rates.get(target_site, 0.02)
        inpatient_rate = complication_rates.get("inpatient_hospital", 0.02)
        
        relative_risk = target_rate / max(inpatient_rate, 0.001)
        safety_margin = 1.0 - relative_risk
        
        if relative_risk < 1.0:
            safety_assessment = "safer_than_inpatient"
        elif relative_risk < 1.1:
            safety_assessment = "comparable_to_inpatient"
        elif relative_risk < 1.3:
            safety_assessment = "slightly_elevated_risk"
        else:
            safety_assessment = "significantly_higher_risk"
        
        return {
            "procedure": procedure_code,
            "target_site": target_site,
            "target_complication_rate": float(target_rate),
            "inpatient_complication_rate": float(inpatient_rate),
            "relative_risk": float(relative_risk),
            "safety_margin": float(safety_margin),
            "assessment": safety_assessment,
            "migration_recommended": safety_assessment in ["safer_than_inpatient", "comparable_to_inpatient"]
        }
    
    def optimize_site_mix(
        self,
        procedure_volumes: Dict[str, int],
        current_distributions: Dict[str, Dict[str, float]],
        total_spend: float
    ) -> Dict:
        total_opportunity = 0.0
        procedure_opportunities = {}
        
        for procedure, volume in procedure_volumes.items():
            if procedure not in current_distributions:
                continue
            
            result = self.compute_migration_opportunity(
                procedure_code=procedure,
                current_site_distribution=current_distributions[procedure],
                allowed_sites=["ambulatory_surgery_center", "physician_office", "hospital_outpatient"],
                clinical_exclusions=[]
            )
            
            if result["best_migration_opportunity"]:
                annual_savings = (
                    volume *
                    result["best_migration_opportunity"]["migratable_fraction"] *
                    result["best_migration_opportunity"]["cost_savings_per_case_pct"] / 100 *
                    5000
                )
                
                procedure_opportunities[procedure] = {
                    "annual_volume": volume,
                    "estimated_savings": float(annual_savings),
                    "target_site": result["best_migration_opportunity"]["target_site"]
                }
                
                total_opportunity += annual_savings
        
        return {
            "total_annual_spend": total_spend,
            "total_savings_opportunity": float(total_opportunity),
            "savings_pct": float(total_opportunity / total_spend * 100) if total_spend > 0 else 0,
            "procedures_with_opportunity": len(procedure_opportunities),
            "top_opportunities": sorted(
                procedure_opportunities.items(),
                key=lambda x: x[1]["estimated_savings"],
                reverse=True
            )[:10]
        }
