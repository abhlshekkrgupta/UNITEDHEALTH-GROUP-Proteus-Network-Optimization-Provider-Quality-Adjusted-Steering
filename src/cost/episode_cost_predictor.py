import numpy as np
from scipy import stats
from sklearn.ensemble import GradientBoostingRegressor
from typing import Dict, List, Tuple, Optional

class EpisodeCostPredictor:
    """
    Bundled episode cost prediction for value-based contracting.
    Predicts total cost of care for defined clinical episodes
    including professional, facility, pharmacy, and post-acute
    components with 90-day post-episode windows.
    """
    
    def __init__(self):
        self.episode_definitions = {}
        self.cost_models = {}
        self.service_categories = [
            "inpatient_facility",
            "outpatient_facility", 
            "professional_services",
            "pharmacy",
            "post_acute_care",
            "durable_medical_equipment",
            "laboratory_pathology",
            "imaging_radiology"
        ]
    
    def define_episode(
        self,
        episode_name: str,
        trigger_codes: List[str],
        lookback_days: int = 30,
        lookforward_days: int = 90,
        exclusion_codes: Optional[List[str]] = None
    ) -> Dict:
        self.episode_definitions[episode_name] = {
            "trigger_codes": trigger_codes,
            "lookback_days": lookback_days,
            "lookforward_days": lookforward_days,
            "exclusion_codes": exclusion_codes or []
        }
        return self.episode_definitions[episode_name]
    
    def compute_expected_cost(
        self,
        episode_type: str,
        patient_risk_score: float,
        provider_efficiency_ratio: float,
        market_cost_index: float,
        episode_severity: float = 1.0
    ) -> Dict:
        base_costs = {
            "total_joint_replacement": 28500,
            "coronary_artery_bypass": 42000,
            "copd_exacerbation": 12500,
            "diabetes_management": 8500,
            "pneumonia_inpatient": 15800,
            "congestive_heart_failure": 18500,
            "spinal_fusion": 52000,
            "maternity_delivery": 11200,
            "knee_arthroscopy": 9800,
            "cardiac_catheterization": 18500
        }
        
        base_cost = base_costs.get(episode_type, 10000)
        
        risk_multiplier = 0.7 + 0.3 * patient_risk_score
        severity_multiplier = 0.5 + 0.5 * episode_severity
        
        expected_total = base_cost * risk_multiplier * severity_multiplier * market_cost_index * provider_efficiency_ratio
        
        cost_breakdown = {
            "inpatient_facility": expected_total * 0.45,
            "outpatient_facility": expected_total * 0.12,
            "professional_services": expected_total * 0.20,
            "pharmacy": expected_total * 0.08,
            "post_acute_care": expected_total * 0.10,
            "durable_medical_equipment": expected_total * 0.02,
            "laboratory_pathology": expected_total * 0.02,
            "imaging_radiology": expected_total * 0.01
        }
        
        return {
            "expected_total_cost": float(expected_total),
            "cost_breakdown": {k: float(v) for k, v in cost_breakdown.items()},
            "risk_multiplier": float(risk_multiplier),
            "severity_multiplier": float(severity_multiplier),
            "market_multiplier": float(market_cost_index)
        }
    
    def predict_episode_cost_variance(
        self,
        provider_id: str,
        episode_type: str,
        historical_episodes: List[Dict],
        n_simulations: int = 1000
    ) -> Dict:
        if len(historical_episodes) < 5:
            return {"status": "insufficient_data", "n_episodes": len(historical_episodes)}
        
        costs = np.array([ep.get("total_cost", 0) for ep in historical_episodes])
        risk_scores = np.array([ep.get("patient_risk_score", 1.0) for ep in historical_episodes])
        
        log_costs = np.log(costs + 1)
        
        mu = np.mean(log_costs)
        sigma = np.std(log_costs)
        
        simulated_costs = np.random.lognormal(mu, sigma, n_simulations)
        
        return {
            "mean_predicted_cost": float(np.mean(simulated_costs)),
            "median_predicted_cost": float(np.median(simulated_costs)),
            "cost_at_80th_pct": float(np.percentile(simulated_costs, 80)),
            "cost_at_95th_pct": float(np.percentile(simulated_costs, 95)),
            "coefficient_of_variation": float(sigma / mu) if mu > 0 else 0,
            "n_historical_episodes": len(historical_episodes),
            "prediction_stability": "high" if len(historical_episodes) > 30 else "moderate"
        }
    
    def identify_cost_outliers(
        self,
        episodes: List[Dict],
        expected_costs: List[float],
        z_score_threshold: float = 2.0
    ) -> Dict:
        actual_costs = np.array([ep.get("total_cost", 0) for ep in episodes])
        expected = np.array(expected_costs)
        
        residuals = actual_costs - expected
        z_scores = (residuals - np.mean(residuals)) / (np.std(residuals) + 1e-10)
        
        outliers = []
        for i, z in enumerate(z_scores):
            if abs(z) > z_score_threshold:
                outliers.append({
                    "episode_index": i,
                    "actual_cost": float(actual_costs[i]),
                    "expected_cost": float(expected[i]),
                    "residual": float(residuals[i]),
                    "z_score": float(z),
                    "direction": "high" if z > 0 else "low"
                })
        
        return {
            "n_episodes": len(episodes),
            "n_outliers": len(outliers),
            "outlier_rate": len(outliers) / max(1, len(episodes)),
            "outliers": sorted(outliers, key=lambda x: abs(x["z_score"]), reverse=True)[:20],
            "mean_residual": float(np.mean(residuals)),
            "std_residual": float(np.std(residuals))
        }
