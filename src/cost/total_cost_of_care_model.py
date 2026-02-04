import numpy as np
from scipy import stats
from typing import Dict, List, Tuple, Optional

class TotalCostOfCareModel:
    """
    12-month total cost of care prediction at the member level.
    Predicts prospective TCOC using claims history, demographics,
    clinical indicators, and social determinants of health.
    Used for provider risk adjustment and network tier assignment.
    """
    
    def __init__(self):
        self.cost_categories = [
            "inpatient_acute",
            "inpatient_non_acute",
            "outpatient_professional",
            "outpatient_facility",
            "pharmacy_brand",
            "pharmacy_generic",
            "pharmacy_specialty",
            "emergency_department",
            "post_acute_skilled_nursing",
            "post_acute_home_health",
            "durable_medical_equipment",
            "laboratory",
            "imaging_advanced",
            "imaging_standard",
            "other_services"
        ]
        self.risk_factors = {}
    
    def compute_expected_annual_cost(
        self,
        age: int,
        gender: str,
        risk_score: float,
        chronic_conditions: List[str],
        prior_year_cost: float,
        market_cost_index: float
    ) -> Dict:
        base_cost = 5800
        
        age_multiplier = 1.0
        if age < 1:
            age_multiplier = 3.2
        elif age < 18:
            age_multiplier = 0.6
        elif age < 45:
            age_multiplier = 0.85
        elif age < 55:
            age_multiplier = 1.2
        elif age < 65:
            age_multiplier = 1.8
        elif age < 75:
            age_multiplier = 2.5
        else:
            age_multiplier = 3.8
        
        risk_multiplier = 0.3 + 0.7 * risk_score
        
        chronic_condition_multiplier = 1.0
        high_cost_conditions = ["esrd", "transplant", "hemophilia", "cystic_fibrosis", "cancer_metastatic"]
        for condition in chronic_conditions:
            if condition in high_cost_conditions:
                chronic_condition_multiplier += 1.5
        
        prior_year_weight = 0.3
        expected_from_model = base_cost * age_multiplier * risk_multiplier * market_cost_index * chronic_condition_multiplier
        
        expected_cost = prior_year_weight * prior_year_cost + (1 - prior_year_weight) * expected_from_model
        
        category_breakdown = {
            "inpatient_acute": expected_cost * 0.22,
            "inpatient_non_acute": expected_cost * 0.05,
            "outpatient_professional": expected_cost * 0.18,
            "outpatient_facility": expected_cost * 0.10,
            "pharmacy_brand": expected_cost * 0.08,
            "pharmacy_generic": expected_cost * 0.04,
            "pharmacy_specialty": expected_cost * 0.07,
            "emergency_department": expected_cost * 0.04,
            "post_acute_skilled_nursing": expected_cost * 0.06,
            "post_acute_home_health": expected_cost * 0.04,
            "durable_medical_equipment": expected_cost * 0.02,
            "laboratory": expected_cost * 0.03,
            "imaging_advanced": expected_cost * 0.04,
            "imaging_standard": expected_cost * 0.02,
            "other_services": expected_cost * 0.01
        }
        
        return {
            "expected_annual_cost": float(expected_cost),
            "cost_breakdown": {k: float(v) for k, v in category_breakdown.items()},
            "age_multiplier": float(age_multiplier),
            "risk_multiplier": float(risk_multiplier),
            "chronic_multiplier": float(chronic_condition_multiplier),
            "market_multiplier": float(market_cost_index),
            "prior_year_influence": float(prior_year_weight)
        }
    
    def compute_cost_trajectory(
        self,
        member_id: str,
        historical_costs: List[float],
        risk_scores: List[float],
        n_forecast_months: int = 12
    ) -> Dict:
        if len(historical_costs) < 6:
            return {"status": "insufficient_history"}
        
        monthly_costs = np.array(historical_costs[-12:])
        
        trend = np.polyfit(range(len(monthly_costs)), monthly_costs, 1)
        
        forecast = np.zeros(n_forecast_months)
        for i in range(n_forecast_months):
            forecast[i] = trend[0] * (len(monthly_costs) + i) + trend[1]
        
        recent_volatility = np.std(monthly_costs[-6:])
        
        forecast_upper = forecast + 1.96 * recent_volatility
        forecast_lower = forecast - 1.96 * recent_volatility
        forecast_lower = np.maximum(forecast_lower, 0)
        
        return {
            "member_id": member_id,
            "forecast_total_12m": float(np.sum(forecast)),
            "forecast_monthly": forecast.tolist(),
            "forecast_upper_bound": forecast_upper.tolist(),
            "forecast_lower_bound": forecast_lower.tolist(),
            "monthly_trend": float(trend[0]),
            "recent_volatility": float(recent_volatility),
            "trend_direction": "increasing" if trend[0] > 50 else "stable" if abs(trend[0]) <= 50 else "decreasing"
        }
    
    def aggregate_panel_cost(
        self,
        member_predictions: List[Dict],
        stratification: Optional[str] = None
    ) -> Dict:
        total_cost = sum(pred["expected_annual_cost"] for pred in member_predictions)
        n_members = len(member_predictions)
        
        costs = np.array([pred["expected_annual_cost"] for pred in member_predictions])
        
        pct_breakpoints = [50, 80, 90, 95, 99]
        cost_at_pct = np.percentile(costs, pct_breakpoints)
        
        cost_concentration = {}
        cumulative = 0
        for pct in [10, 20, 30, 40, 50]:
            threshold = np.percentile(costs, 100 - pct)
            top_cost = np.sum(costs[costs >= threshold])
            cost_concentration[f"top_{pct}pct"] = float(top_cost / total_cost * 100)
        
        return {
            "total_panel_cost": float(total_cost),
            "n_members": n_members,
            "mean_cost": float(np.mean(costs)),
            "median_cost": float(np.median(costs)),
            "cost_at_percentiles": {str(p): float(v) for p, v in zip(pct_breakpoints, cost_at_pct)},
            "cost_concentration": cost_concentration,
            "pct_high_cost_members": float(np.mean(costs > 50000) * 100),
            "gini_coefficient": self._compute_gini(costs)
        }
    
    def _compute_gini(self, values: np.ndarray) -> float:
        sorted_vals = np.sort(values)
        n = len(sorted_vals)
        index = np.arange(1, n + 1)
        return float((2 * np.sum(index * sorted_vals)) / (n * np.sum(sorted_vals)) - (n + 1) / n)
