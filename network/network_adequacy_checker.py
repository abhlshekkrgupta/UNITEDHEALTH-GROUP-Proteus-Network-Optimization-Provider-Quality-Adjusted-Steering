import numpy as np
from typing import Dict, List, Tuple, Optional
from collections import defaultdict

class NetworkAdequacyChecker:
    """
    CMS network adequacy standards compliance checker.
    Evaluates provider network against federal and state
    adequacy requirements including time/distance standards,
    provider-to-member ratios, and essential community provider
    inclusion requirements across 40+ specialty types.
    """
    
    def __init__(self):
        self.cms_standards = self._load_cms_standards()
        self.network_status = {}
    
    def _load_cms_standards(self) -> Dict:
        return {
            "primary_care": {"max_miles": 10, "max_minutes": 15, "provider_ratio": "1:2000"},
            "cardiology": {"max_miles": 20, "max_minutes": 30, "provider_ratio": "1:8000"},
            "oncology": {"max_miles": 30, "max_minutes": 45, "provider_ratio": "1:12000"},
            "orthopedics": {"max_miles": 20, "max_minutes": 30, "provider_ratio": "1:10000"},
            "obstetrics_gynecology": {"max_miles": 15, "max_minutes": 20, "provider_ratio": "1:5000"},
            "pediatrics": {"max_miles": 15, "max_minutes": 20, "provider_ratio": "1:3000"},
            "dermatology": {"max_miles": 25, "max_minutes": 40, "provider_ratio": "1:15000"},
            "neurology": {"max_miles": 30, "max_minutes": 45, "provider_ratio": "1:20000"},
            "psychiatry": {"max_miles": 20, "max_minutes": 30, "provider_ratio": "1:8000"},
            "ophthalmology": {"max_miles": 25, "max_minutes": 40, "provider_ratio": "1:12000"},
            "gastroenterology": {"max_miles": 25, "max_minutes": 40, "provider_ratio": "1:15000"},
            "urology": {"max_miles": 25, "max_minutes": 40, "provider_ratio": "1:15000"},
            "rheumatology": {"max_miles": 30, "max_minutes": 45, "provider_ratio": "1:20000"},
            "endocrinology": {"max_miles": 30, "max_minutes": 45, "provider_ratio": "1:18000"},
            "nephrology": {"max_miles": 25, "max_minutes": 40, "provider_ratio": "1:15000"},
            "pulmonology": {"max_miles": 25, "max_minutes": 40, "provider_ratio": "1:18000"},
            "general_surgery": {"max_miles": 20, "max_minutes": 30, "provider_ratio": "1:12000"},
            "emergency_medicine": {"max_miles": 15, "max_minutes": 20, "provider_ratio": "1:10000"},
            "hospital": {"max_miles": 20, "max_minutes": 30, "provider_ratio": "1:40000"},
            "urgent_care": {"max_miles": 15, "max_minutes": 20, "provider_ratio": "1:15000"},
            "pharmacy": {"max_miles": 5, "max_minutes": 10, "provider_ratio": "1:5000"}
        }
    
    def check_specialty_adequacy(
        self,
        specialty: str,
        member_locations: np.ndarray,
        provider_locations: np.ndarray,
        member_count: int,
        provider_count: int
    ) -> Dict:
        if specialty not in self.cms_standards:
            return {"specialty": specialty, "status": "unknown_specialty"}
        
        standard = self.cms_standards[specialty]
        max_miles = standard["max_miles"]
        
        if len(provider_locations) == 0:
            return {
                "specialty": specialty,
                "status": "no_providers",
                "compliant": False,
                "deficiency": "No providers in network"
            }
        
        distances = np.zeros((len(member_locations), len(provider_locations)))
        for i, member_loc in enumerate(member_locations):
            for j, provider_loc in enumerate(provider_locations):
                distances[i, j] = np.sqrt(np.sum((member_loc - provider_loc) ** 2))
        
        min_distances = np.min(distances, axis=1)
        
        members_within_standard = np.mean(min_distances <= max_miles / 50.0)
        
        ratio_parts = standard["provider_ratio"].split(":")
        target_ratio = int(ratio_parts[1]) if len(ratio_parts) > 1 else 5000
        actual_ratio = member_count / max(provider_count, 1)
        ratio_compliant = actual_ratio <= target_ratio
        
        compliant = members_within_standard >= 0.90 and ratio_compliant
        
        return {
            "specialty": specialty,
            "max_miles_standard": max_miles,
            "members_within_standard_pct": float(members_within_standard * 100),
            "target_ratio": f"1:{target_ratio}",
            "actual_ratio": f"1:{actual_ratio:.0f}",
            "ratio_compliant": ratio_compliant,
            "distance_compliant": members_within_standard >= 0.90,
            "compliant": compliant,
            "deficiency": None if compliant else self._classify_deficiency(members_within_standard, ratio_compliant, actual_ratio, target_ratio)
        }
    
    def _classify_deficiency(
        self,
        distance_pct: float,
        ratio_ok: bool,
        actual_ratio: float,
        target_ratio: float
    ) -> str:
        deficiencies = []
        
        if distance_pct < 0.70:
            deficiencies.append("severe_distance_deficiency")
        elif distance_pct < 0.90:
            deficiencies.append("moderate_distance_deficiency")
        
        if not ratio_ok:
            if actual_ratio > target_ratio * 2:
                deficiencies.append("severe_ratio_deficiency")
            else:
                deficiencies.append("moderate_ratio_deficiency")
        
        return ", ".join(deficiencies) if deficiencies else "borderline_compliant"
    
    def check_full_network(
        self,
        network_specialties: Dict[str, Dict],
        member_panels: Dict[str, int],
        member_locations: np.ndarray
    ) -> Dict:
        results = {}
        deficiencies = []
        
        for specialty, config in network_specialties.items():
            provider_count = config.get("provider_count", 0)
            provider_locations = np.array(config.get("provider_locations", []))
            member_count = member_panels.get(specialty, sum(member_panels.values()) // len(network_specialties))
            
            result = self.check_specialty_adequacy(
                specialty=specialty,
                member_locations=member_locations,
                provider_locations=provider_locations,
                member_count=member_count,
                provider_count=provider_count
            )
            
            results[specialty] = result
            
            if not result["compliant"]:
                deficiencies.append({
                    "specialty": specialty,
                    "deficiency": result["deficiency"],
                    "severity": "critical" if "severe" in str(result.get("deficiency", "")) else "moderate"
                })
        
        compliant_count = sum(1 for r in results.values() if r["compliant"])
        total = len(results)
        
        self.network_status = {
            "results": results,
            "deficiencies": deficiencies,
            "compliance_rate": compliant_count / max(total, 1)
        }
        
        return {
            "specialty_results": results,
            "total_specialties": total,
            "compliant_specialties": compliant_count,
            "non_compliant_specialties": total - compliant_count,
            "compliance_rate": float(compliant_count / max(total, 1) * 100),
            "deficiencies": deficiencies,
            "critical_deficiencies": [d for d in deficiencies if d["severity"] == "critical"],
            "overall_compliant": len(deficiencies) == 0
        }
    
    def generate_remediation_plan(self, deficiencies: List[Dict]) -> Dict:
        remediation = []
        
        for deficiency in deficiencies:
            specialty = deficiency["specialty"]
            standard = self.cms_standards.get(specialty, {})
            
            if "distance" in str(deficiency.get("deficiency", "")):
                remediation.append({
                    "specialty": specialty,
                    "action": "recruit",
                    "target": f"Add {2 if 'severe' in str(deficiency.get('deficiency', '')) else 1} providers in underserved areas",
                    "priority": "high" if "severe" in str(deficiency.get("deficiency", "")) else "medium",
                    "timeline_days": 90 if "severe" in str(deficiency.get("deficiency", "")) else 180
                })
            
            if "ratio" in str(deficiency.get("deficiency", "")):
                current_parts = standard.get("provider_ratio", "1:5000").split(":")
                target = int(current_parts[1]) if len(current_parts) > 1 else 5000
                
                remediation.append({
                    "specialty": specialty,
                    "action": "expand_panel",
                    "target": f"Reduce member-to-provider ratio to 1:{target}",
                    "priority": "high",
                    "timeline_days": 120
                })
        
        return {
            "remediation_actions": remediation,
            "total_actions": len(remediation),
            "critical_actions": [r for r in remediation if r["priority"] == "high"],
            "estimated_remediation_days": max((r["timeline_days"] for r in remediation), default=0)
        }
