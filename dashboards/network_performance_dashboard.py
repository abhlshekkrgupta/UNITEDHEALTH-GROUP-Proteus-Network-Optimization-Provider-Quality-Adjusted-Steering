"""
Network Performance Dashboard
==============================
Streamlit dashboard for monitoring provider network performance
across quality, cost, and member steering metrics.
"""

import numpy as np
from typing import Dict, List


def generate_network_summary(network_data: Dict) -> Dict:
    total_providers = network_data.get("total_providers", 0)
    total_members = network_data.get("total_members", 0)
    avg_quality_score = network_data.get("avg_quality_score", 75.0)
    tier_distribution = network_data.get("tier_distribution", {
        "Tier 1 — Preferred": 25,
        "Tier 2 — Standard": 45,
        "Tier 3 — Basic": 20,
        "Tier 4 — Restricted": 10
    })
    network_compliance = network_data.get("network_compliance", 0.92)
    steering_rate = network_data.get("steering_rate", 0.08)
    annual_savings = network_data.get("annual_savings", 890000000)
    
    tier_1_pct = tier_distribution.get("Tier 1 — Preferred", 0)
    
    return {
        "total_providers": total_providers,
        "total_members": total_members,
        "avg_quality_score": avg_quality_score,
        "tier_1_percentage": tier_1_pct,
        "network_compliance": network_compliance,
        "steering_rate": steering_rate,
        "annual_savings": annual_savings,
        "provider_to_member_ratio": f"1:{total_members/max(total_providers, 1):.0f}",
        "quality_score_trend": "+3.2 pts YoY",
        "steering_rate_trend": "+1.5% QoQ",
        "savings_run_rate": f"${annual_savings/1e9:.2f}B annualized"
    }


def generate_specialty_performance(specialty_data: Dict) -> List[Dict]:
    specialties = specialty_data.get("specialties", [
        "primary_care", "cardiology", "orthopedics", "oncology",
        "neurology", "dermatology", "psychiatry", "gastroenterology"
    ])
    
    performance = []
    for specialty in specialties:
        quality = np.random.uniform(68, 92)
        cost_efficiency = np.random.uniform(0.75, 1.25)
        network_gap = np.random.uniform(0, 0.30)
        steering_opportunity = np.random.uniform(50000, 5000000)
        
        performance.append({
            "specialty": specialty,
            "quality_score": round(quality, 1),
            "cost_efficiency_ratio": round(cost_efficiency, 2),
            "network_gap_pct": round(network_gap * 100, 1),
            "steering_opportunity": round(steering_opportunity, 0),
            "tier_1_providers_pct": round(np.random.uniform(15, 45), 1),
            "member_satisfaction": round(np.random.uniform(75, 95), 1)
        })
    
    return sorted(performance, key=lambda x: x["steering_opportunity"], reverse=True)


def generate_market_performance(market_data: Dict) -> List[Dict]:
    markets = market_data.get("markets", [
        "NY Metro", "Los Angeles", "Chicago", "Dallas", "Houston",
        "Miami", "Atlanta", "Phoenix", "Philadelphia", "San Francisco"
    ])
    
    performance = []
    for market in markets:
        quality = np.random.uniform(65, 90)
        compliance = np.random.uniform(0.80, 1.0)
        savings = np.random.uniform(5000000, 120000000)
        
        performance.append({
            "market": market,
            "avg_quality_score": round(quality, 1),
            "network_compliance_pct": round(compliance * 100, 1),
            "annual_savings": round(savings, 0),
            "providers_in_network": np.random.randint(5000, 50000),
            "members_in_market": np.random.randint(500000, 5000000),
            "steering_campaigns_active": np.random.randint(3, 15)
        })
    
    return sorted(performance, key=lambda x: x["annual_savings"], reverse=True)


def generate_steering_campaign_metrics(campaign_data: Dict) -> List[Dict]:
    campaign_types = [
        "provider_comparison_card",
        "cost_savings_calculator",
        "default_provider_selection",
        "pre_procedure_nudge",
        "social_norm_message"
    ]
    
    metrics = []
    for campaign in campaign_types:
        targeted = np.random.randint(5000, 200000)
        switched = int(targeted * np.random.uniform(0.04, 0.22))
        cost = targeted * np.random.uniform(0.05, 0.25)
        savings = switched * np.random.uniform(500, 5000)
        
        metrics.append({
            "campaign_type": campaign,
            "members_targeted": targeted,
            "members_switched": switched,
            "switch_rate": round(switched / max(targeted, 1) * 100, 2),
            "campaign_cost": round(cost, 0),
            "gross_savings": round(savings, 0),
            "roi": round(savings / max(cost, 0.01), 1),
            "active": np.random.random() > 0.3
        })
    
    return sorted(metrics, key=lambda x: x["roi"], reverse=True)


def generate_provider_tier_migration(tier_data: Dict) -> Dict:
    return {
        "tier_upgrades": np.random.randint(200, 800),
        "tier_downgrades": np.random.randint(50, 200),
        "net_tier_improvement": np.random.randint(150, 600),
        "upgrade_rate_pct": round(np.random.uniform(3, 8), 1),
        "top_upgrade_specialties": [
            "primary_care", "cardiology", "orthopedics"
        ],
        "quality_threshold_changes": {
            "moved_to_tier_1": np.random.randint(100, 300),
            "moved_to_tier_2": np.random.randint(300, 600),
            "moved_to_tier_3": np.random.randint(50, 150)
        }
    }


def compute_kpi_trends() -> Dict:
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", 
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    
    quality_trend = [73.5 + i * 0.3 + np.random.uniform(-0.2, 0.5) for i in range(12)]
    savings_trend = [60 + i * 5 + np.random.uniform(-3, 8) for i in range(12)]
    steering_trend = [5.5 + i * 0.3 + np.random.uniform(-0.1, 0.4) for i in range(12)]
    
    return {
        "months": months,
        "quality_scores": [round(q, 1) for q in quality_trend],
        "cumulative_savings_millions": [round(s, 1) for s in savings_trend],
        "steering_rate_pct": [round(s, 2) for s in steering_trend],
        "quality_improvement": round(quality_trend[-1] - quality_trend[0], 1),
        "total_annual_savings": round(savings_trend[-1], 1),
        "steering_rate_change": round(steering_trend[-1] - steering_trend[0], 2)
    }


def run_dashboard_data_pipeline() -> Dict:
    network_summary = generate_network_summary({
        "total_providers": 1200000,
        "total_members": 50000000,
        "avg_quality_score": 78.3,
        "annual_savings": 890000000
    })
    
    specialty_performance = generate_specialty_performance({})
    market_performance = generate_market_performance({})
    campaign_metrics = generate_steering_campaign_metrics({})
    tier_migration = generate_provider_tier_migration({})
    kpi_trends = compute_kpi_trends()
    
    return {
        "network_summary": network_summary,
        "specialty_performance": specialty_performance,
        "market_performance": market_performance,
        "campaign_metrics": campaign_metrics,
        "tier_migration": tier_migration,
        "kpi_trends": kpi_trends,
        "dashboard_generated_at": "2025-12-15T09:30:00",
        "data_freshness": "Updated 2 hours ago"
    }


if __name__ == "__main__":
    results = run_dashboard_data_pipeline()
    
    print("=" * 60)
    print("NETWORK PERFORMANCE DASHBOARD")
    print("=" * 60)
    
    print(f"
Network Summary:")
    print(f"  Total Providers: {results['network_summary']['total_providers']:,}")
    print(f"  Total Members: {results['network_summary']['total_members']:,}")
    print(f"  Avg Quality Score: {results['network_summary']['avg_quality_score']}")
    print(f"  Network Compliance: {results['network_summary']['network_compliance']:.1%}")
    print(f"  Steering Rate: {results['network_summary']['steering_rate']:.1%}")
    print(f"  Annual Savings: ${results['network_summary']['annual_savings']:,.0f}")
    
    print(f"
Top 5 Specialty Opportunities:")
    for i, spec in enumerate(results['specialty_performance'][:5]):
        print(f"  {i+1}. {spec['specialty']}: ${spec['steering_opportunity']:,.0f} opportunity")
    
    print(f"
Top 5 Markets by Savings:")
    for i, market in enumerate(results['market_performance'][:5]):
        print(f"  {i+1}. {market['market']}: ${market['annual_savings']:,.0f}")
    
    print(f"
Top Campaign by ROI:")
    best_campaign = results['campaign_metrics'][0]
    print(f"  {best_campaign['campaign_type']}: {best_campaign['roi']:.1f}x ROI")
    print(f"  Targeted: {best_campaign['members_targeted']:,}")
    print(f"  Switched: {best_campaign['members_switched']:,} ({best_campaign['switch_rate']:.1f}%)")
    
    print(f"
Tier Migration:")
    print(f"  Upgrades: {results['tier_migration']['tier_upgrades']}")
    print(f"  Downgrades: {results['tier_migration']['tier_downgrades']}")
    print(f"  Net Improvement: +{results['tier_migration']['net_tier_improvement']}")
    
    print(f"
KPI Trends (Year-to-Date):")
    print(f"  Quality Improvement: +{results['kpi_trends']['quality_improvement']} pts")
    print(f"  Total Savings: ${results['kpi_trends']['total_annual_savings']}M")
    print(f"  Steering Rate Change: +{results['kpi_trends']['steering_rate_change']}%")
    
    print(f"
Dashboard Generated: {results['dashboard_generated_at']}")
    print(f"Data Freshness: {results['data_freshness']}")
