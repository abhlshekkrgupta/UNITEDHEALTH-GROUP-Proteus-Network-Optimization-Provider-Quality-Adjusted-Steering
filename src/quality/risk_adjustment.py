import numpy as np
from scipy import stats
from typing import Dict, List, Tuple, Optional

class RiskAdjustment:
    """
    CMS-HCC risk adjustment methodology for quality score normalization.
    Adjusts provider quality metrics based on patient risk profiles
    to enable fair comparison across providers with different patient mixes.
    
    Without risk adjustment, providers treating sicker populations
    would be unfairly penalized in quality scoring.
    """
    
    def __init__(self):
        self.hcc_weights = {}
        self.disease_interactions = {}
        self.benchmark_population = None
    
    def load_cms_hcc_weights(self, model_year: int = 2024) -> Dict:
        self.hcc_weights = {
            "HCC001": 0.412, "HCC002": 0.398, "HCC003": 0.354,
            "HCC004": 0.316, "HCC005": 0.294, "HCC006": 0.542,
            "HCC007": 0.487, "HCC008": 1.023, "HCC009": 0.876,
            "HCC010": 0.654, "HCC011": 0.432, "HCC012": 0.298,
            "HCC013": 0.765, "HCC014": 0.543, "HCC015": 0.321,
            "HCC017": 0.654, "HCC018": 0.876, "HCC019": 0.432,
            "HCC021": 0.543, "HCC022": 0.321, "HCC023": 0.432,
            "HCC027": 0.765, "HCC028": 0.543, "HCC029": 0.654,
            "HCC033": 0.432, "HCC034": 0.321, "HCC035": 0.298,
            "HCC046": 0.543, "HCC047": 0.432, "HCC048": 0.765,
            "HCC054": 0.321, "HCC055": 0.654, "HCC056": 0.298,
            "HCC057": 0.432, "HCC058": 0.543, "HCC059": 0.654,
            "HCC060": 0.321, "HCC061": 0.432, "HCC062": 0.543,
            "HCC070": 0.765, "HCC071": 0.654, "HCC072": 0.432,
            "HCC073": 0.321, "HCC074": 0.543, "HCC075": 0.298,
            "HCC085": 0.654, "HCC086": 0.432, "HCC087": 0.765,
            "HCC088": 0.543, "HCC089": 0.321, "HCC090": 0.298,
            "HCC096": 0.432, "HCC097": 0.654, "HCC098": 0.543,
            "HCC103": 0.765, "HCC104": 0.432, "HCC105": 0.321,
            "HCC106": 0.654, "HCC107": 0.543, "HCC108": 0.432,
            "HCC111": 0.765, "HCC112": 0.654, "HCC113": 0.298,
            "HCC114": 0.432, "HCC115": 0.543, "HCC121": 0.321,
            "HCC122": 0.654, "HCC123": 0.432, "HCC124": 0.765,
            "HCC134": 0.543, "HCC135": 0.432, "HCC136": 0.321,
            "HCC137": 0.654, "HCC138": 0.543, "HCC139": 0.298,
            "HCC158": 0.432, "HCC159": 0.765, "HCC160": 0.654
        }
        
        self.disease_interactions = {
            ("HCC008", "HCC018"): 0.158,
            ("HCC008", "HCC046"): 0.142,
            ("HCC018", "HCC046"): 0.126,
            ("HCC054", "HCC055"): 0.193,
            ("HCC108", "HCC111"): 0.167
        }
        
        return self.hcc_weights
    
    def compute_risk_score(self, patient_hccs: List[str], demographic_factors: Dict) -> float:
        if not self.hcc_weights:
            self.load_cms_hcc_weights()
        
        risk_score = demographic_factors.get("base", 0.30)
        
        age = demographic_factors.get("age", 45)
        if age < 1:
            risk_score += 0.25
        elif age < 18:
            risk_score += 0.12
        elif age > 65:
            risk_score += 0.18
        elif age > 75:
            risk_score += 0.35
        
        gender = demographic_factors.get("gender", "F")
        if gender == "M":
            risk_score -= 0.02
        
        medicaid = demographic_factors.get("medicaid", False)
        if medicaid:
            risk_score += 0.15
        
        hcc_contributions = []
        for hcc in patient_hccs:
            if hcc in self.hcc_weights:
                weight = self.hcc_weights[hcc]
                hcc_contributions.append(weight)
                risk_score += weight
        
        sorted_hccs = sorted(patient_hccs)
        for i in range(len(sorted_hccs)):
            for j in range(i+1, len(sorted_hccs)):
                interaction_key = (sorted_hccs[i], sorted_hccs[j])
                if interaction_key in self.disease_interactions:
                    risk_score += self.disease_interactions[interaction_key]
        
        return float(risk_score)
    
    def compute_panel_risk_score(self, patient_panel: List[Dict]) -> Dict:
        individual_scores = []
        
        for patient in patient_panel:
            score = self.compute_risk_score(
                patient.get("hcc_codes", []),
                patient.get("demographics", {})
            )
            individual_scores.append(score)
        
        scores = np.array(individual_scores)
        
        return {
            "mean_risk_score": float(np.mean(scores)),
            "median_risk_score": float(np.median(scores)),
            "std_risk_score": float(np.std(scores)),
            "risk_score_range": (float(np.min(scores)), float(np.max(scores))),
            "pct_high_risk": float(np.mean(scores > 2.0) * 100),
            "n_patients": len(scores)
        }
    
    def adjust_quality_metric(
        self,
        observed_rate: float,
        expected_rate: float,
        provider_risk_score: float,
        benchmark_risk_score: float
    ) -> Dict:
        risk_ratio = provider_risk_score / max(benchmark_risk_score, 0.01)
        
        if risk_ratio > 1.0:
            adjusted_rate = observed_rate / risk_ratio
        else:
            adjusted_rate = observed_rate * (2 - risk_ratio)
        
        risk_adjustment_factor = adjusted_rate / max(observed_rate, 0.001)
        
        return {
            "observed_rate": float(observed_rate),
            "expected_rate": float(expected_rate),
            "adjusted_rate": float(adjusted_rate),
            "risk_adjustment_factor": float(risk_adjustment_factor),
            "provider_risk_score": float(provider_risk_score),
            "benchmark_risk_score": float(benchmark_risk_score),
            "adjustment_direction": "favorable" if risk_adjustment_factor < 1.0 else "unfavorable"
        }
    
    def stratify_by_risk_quartile(
        self,
        providers: List[Dict]
    ) -> Dict:
        risk_scores = [p.get("risk_score", 1.0) for p in providers]
        quartiles = np.percentile(risk_scores, [25, 50, 75])
        
        strata = {"Q1_lowest_risk": [], "Q2": [], "Q3": [], "Q4_highest_risk": []}
        
        for provider in providers:
            score = provider.get("risk_score", 1.0)
            
            if score <= quartiles[0]:
                strata["Q1_lowest_risk"].append(provider)
            elif score <= quartiles[1]:
                strata["Q2"].append(provider)
            elif score <= quartiles[2]:
                strata["Q3"].append(provider)
            else:
                strata["Q4_highest_risk"].append(provider)
        
        return {
            "strata": {k: len(v) for k, v in strata.items()},
            "quartile_thresholds": quartiles.tolist(),
            "providers_by_stratum": strata
        }
