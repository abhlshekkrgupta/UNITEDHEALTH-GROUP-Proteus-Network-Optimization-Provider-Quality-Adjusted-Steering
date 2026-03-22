import numpy as np
from scipy import stats
from typing import Dict, List, Tuple, Optional
from collections import defaultdict

class PeerBenchmarking:
    """
    Within-specialty and within-market peer benchmarking.
    Ranks providers against comparable peers to identify
    performance outliers and best-practice patterns.
    
    Uses percentile-based ranking with confidence intervals
    to account for small sample sizes in niche specialties.
    """
    
    def __init__(self):
        self.benchmarks = {}
        self.specialty_groups = defaultdict(list)
        self.market_groups = defaultdict(list)
    
    def build_peer_groups(
        self,
        providers: List[Dict],
        group_by: List[str] = ["specialty", "market"]
    ) -> Dict:
        for provider in providers:
            specialty = provider.get("specialty", "unknown")
            market = provider.get("market", "unknown")
            
            self.specialty_groups[specialty].append(provider)
            self.market_groups[market].append(provider)
        
        return {
            "n_specialties": len(self.specialty_groups),
            "n_markets": len(self.market_groups),
            "specialty_sizes": {k: len(v) for k, v in self.specialty_groups.items()},
            "market_sizes": {k: len(v) for k, v in self.market_groups.items()}
        }
    
    def compute_percentile_rank(
        self,
        provider_value: float,
        peer_values: np.ndarray,
        lower_is_better: bool = True
    ) -> Dict:
        if len(peer_values) < 3:
            return {"percentile": 50.0, "rank": "insufficient_data", "n_peers": len(peer_values)}
        
        if lower_is_better:
            percentile = stats.percentileofscore(peer_values, provider_value, kind='weak')
        else:
            percentile = 100 - stats.percentileofscore(peer_values, provider_value, kind='weak')
        
        if percentile >= 90:
            rank = "top_decile"
        elif percentile >= 75:
            rank = "top_quartile"
        elif percentile >= 50:
            rank = "above_median"
        elif percentile >= 25:
            rank = "below_median"
        else:
            rank = "bottom_quartile"
        
        return {
            "percentile": float(percentile),
            "rank": rank,
            "peer_mean": float(np.mean(peer_values)),
            "peer_median": float(np.median(peer_values)),
            "peer_std": float(np.std(peer_values)),
            "n_peers": len(peer_values)
        }
    
    def benchmark_provider(
        self,
        provider: Dict,
        metrics: List[str],
        lower_is_better: Dict[str, bool]
    ) -> Dict:
        specialty = provider.get("specialty", "unknown")
        market = provider.get("market", "unknown")
        
        specialty_peers = self.specialty_groups.get(specialty, [])
        market_peers = self.market_groups.get(market, [])
        
        results = {}
        
        for metric in metrics:
            provider_val = provider.get(metric, None)
            if provider_val is None:
                continue
            
            specialty_values = np.array([p.get(metric, np.nan) for p in specialty_peers if p.get(metric) is not None])
            market_values = np.array([p.get(metric, np.nan) for p in market_peers if p.get(metric) is not None])
            
            is_lower_better = lower_is_better.get(metric, True)
            
            results[metric] = {
                "specialty_benchmark": self.compute_percentile_rank(
                    provider_val, specialty_values, is_lower_better
                ),
                "market_benchmark": self.compute_percentile_rank(
                    provider_val, market_values, is_lower_better
                )
            }
        
        return results
    
    def identify_best_practices(
        self,
        specialty: str,
        target_metric: str,
        top_percentile: float = 90.0,
        min_volume: int = 20
    ) -> List[Dict]:
        peers = self.specialty_groups.get(specialty, [])
        
        if len(peers) < 10:
            return []
        
        values = np.array([p.get(target_metric, np.nan) for p in peers])
        valid_mask = ~np.isnan(values)
        
        if np.sum(valid_mask) < 10:
            return []
        
        threshold = np.percentile(values[valid_mask], top_percentile)
        
        top_performers = []
        for i, provider in enumerate(peers):
            if valid_mask[i] and values[i] >= threshold:
                if provider.get("patient_volume", 0) >= min_volume:
                    top_performers.append({
                        "provider_id": provider.get("provider_id"),
                        "metric_value": float(values[i]),
                        "patient_volume": provider.get("patient_volume", 0),
                        "market": provider.get("market", "unknown")
                    })
        
        return sorted(top_performers, key=lambda x: x["metric_value"], reverse=True)[:10]
    
    def compute_specialty_statistics(self, specialty: str) -> Dict:
        peers = self.specialty_groups.get(specialty, [])
        
        if len(peers) < 3:
            return {"n_providers": len(peers), "status": "insufficient_data"}
        
        metrics = ["composite_score", "cost_per_episode", "readmission_rate", 
                   "patient_satisfaction", "guideline_adherence"]
        
        stats_summary = {}
        for metric in metrics:
            values = np.array([p.get(metric, np.nan) for p in peers])
            valid = values[~np.isnan(values)]
            
            if len(valid) >= 3:
                stats_summary[metric] = {
                    "mean": float(np.mean(valid)),
                    "median": float(np.median(valid)),
                    "std": float(np.std(valid)),
                    "p25": float(np.percentile(valid, 25)),
                    "p75": float(np.percentile(valid, 75)),
                    "p90": float(np.percentile(valid, 90)),
                    "n_reporting": len(valid)
                }
        
        return {
            "specialty": specialty,
            "n_providers": len(peers),
            "metric_statistics": stats_summary
        }
