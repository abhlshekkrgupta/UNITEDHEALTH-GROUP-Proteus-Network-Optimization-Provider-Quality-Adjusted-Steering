import numpy as np
from scipy import stats
from sklearn.ensemble import GradientBoostingRegressor
from typing import Dict, List, Tuple, Optional

class ProviderScoringModel:
    """
    Multi-dimensional provider quality scoring engine.
    Scores providers across outcomes, efficiency, appropriateness,
    and patient experience — weighted by line of business
    and network tier requirements.
    """
    
    def __init__(self):
        self.domains = {
            "clinical_outcomes": 0.35,
            "cost_efficiency": 0.25,
            "appropriateness": 0.20,
            "patient_experience": 0.10,
            "care_coordination": 0.10
        }
        self.provider_scores = {}
        self.specialty_benchmarks = {}
    
    def score_clinical_outcomes(
        self,
        observed_complications: float,
        expected_complications: float,
        readmission_rate: float,
        benchmark_readmission: float,
        mortality_ratio: float
    ) -> Dict:
        complication_score = max(0, min(100, (1 - observed_complications / max(expected_complications, 0.001)) * 100))
        readmission_score = max(0, min(100, (1 - readmission_rate / max(benchmark_readmission, 0.001)) * 100))
        mortality_score = max(0, min(100, (1 - max(0, mortality_ratio - 1.0)) * 100))
        
        composite = (complication_score * 0.4 + readmission_score * 0.35 + mortality_score * 0.25)
        
        return {
            "complication_score": float(complication_score),
            "readmission_score": float(readmission_score),
            "mortality_score": float(mortality_score),
            "composite_outcomes_score": float(composite)
        }
    
    def score_cost_efficiency(
        self,
        observed_cost_per_episode: float,
        expected_cost_per_episode: float,
        specialty_avg_cost: float,
        case_mix_index: float
    ) -> Dict:
        efficiency_ratio = observed_cost_per_episode / max(expected_cost_per_episode, 0.01)
        efficiency_score = max(0, min(100, (1 - max(0, efficiency_ratio - 0.85)) * 200))
        
        cost_percentile = observed_cost_per_episode / max(specialty_avg_cost, 0.01)
        if cost_percentile < 0.8:
            cost_tier = "low_cost"
        elif cost_percentile < 1.1:
            cost_tier = "average_cost"
        else:
            cost_tier = "high_cost"
        
        return {
            "efficiency_score": float(efficiency_score),
            "efficiency_ratio": float(efficiency_ratio),
            "cost_tier": cost_tier,
            "case_mix_adjusted": case_mix_index > 0.9
        }
    
    def score_appropriateness(
        self,
        unnecessary_procedures_rate: float,
        guideline_adherence_rate: float,
        imaging_appropriateness: float,
        antibiotic_stewardship_score: float
    ) -> Dict:
        unnecessary_penalty = max(0, unnecessary_procedures_rate * 100)
        appropriateness_score = (
            guideline_adherence_rate * 40 +
            imaging_appropriateness * 30 +
            antibiotic_stewardship_score * 20 -
            unnecessary_penalty * 10
        )
        
        appropriateness_score = max(0, min(100, appropriateness_score))
        
        return {
            "appropriateness_score": float(appropriateness_score),
            "guideline_adherence": float(guideline_adherence_rate * 100),
            "imaging_score": float(imaging_appropriateness * 100),
            "unnecessary_procedure_flag": unnecessary_procedures_rate > 0.05
        }
    
    def score_patient_experience(
        self,
        cahps_composite: float,
        net_promoter_score: float,
        complaint_rate: float,
        access_to_care_days: float
    ) -> Dict:
        cahps_score = max(0, min(100, cahps_composite * 100))
        nps_score = max(0, min(100, (net_promoter_score + 100) / 2))
        
        complaint_penalty = max(0, complaint_rate * 500)
        access_score = max(0, min(100, 100 - access_to_care_days * 5))
        
        composite = (cahps_score * 0.35 + nps_score * 0.25 + access_score * 0.25 - complaint_penalty * 0.15)
        composite = max(0, min(100, composite))
        
        return {
            "patient_experience_score": float(composite),
            "cahps_score": float(cahps_score),
            "nps_score": float(nps_score),
            "access_score": float(access_score)
        }
    
    def compute_composite_score(self, domain_scores: Dict[str, float]) -> Dict:
        composite = sum(
            domain_scores.get(domain, 0) * weight
            for domain, weight in self.domains.items()
        )
        
        if composite >= 85:
            tier = "Tier 1 — Preferred"
        elif composite >= 70:
            tier = "Tier 2 — Standard"
        elif composite >= 55:
            tier = "Tier 3 — Basic"
        else:
            tier = "Tier 4 — Restricted"
        
        return {
            "composite_score": float(composite),
            "tier": tier,
            "domain_scores": domain_scores,
            "tier_assignment_confidence": min(1.0, max(0.5, composite / 100))
        }
    
    def score_provider(
        self,
        provider_id: str,
        specialty: str,
        outcome_metrics: Dict,
        cost_metrics: Dict,
        appropriateness_metrics: Dict,
        experience_metrics: Dict
    ) -> Dict:
        outcomes = self.score_clinical_outcomes(**outcome_metrics)
        efficiency = self.score_cost_efficiency(**cost_metrics)
        appropriateness = self.score_appropriateness(**appropriateness_metrics)
        experience = self.score_patient_experience(**experience_metrics)
        
        domain_scores = {
            "clinical_outcomes": outcomes["composite_outcomes_score"],
            "cost_efficiency": efficiency["efficiency_score"],
            "appropriateness": appropriateness["appropriateness_score"],
            "patient_experience": experience["patient_experience_score"],
            "care_coordination": 75.0
        }
        
        composite = self.compute_composite_score(domain_scores)
        
        self.provider_scores[provider_id] = {
            "specialty": specialty,
            "composite": composite,
            "outcomes": outcomes,
            "efficiency": efficiency,
            "appropriateness": appropriateness,
            "experience": experience
        }
        
        return self.provider_scores[provider_id]
