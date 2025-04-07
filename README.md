# Provider Network Optimizer (Proteus)

> **Deployed Context:** UnitedHealth Group / CVS Health — Network Management
> **Scale:** 1.2M providers, 50M members, 200+ markets
> **Impact:** $890M medical cost reduction through quality-adjusted steering

---

## The Core Question

You have 50 million members and 1.2 million providers. How do you steer members to the right providers without anyone feeling like they're being steered?

This is the fundamental tension in healthcare network optimization. Members want freedom of choice. Employers want cost control. Providers want fair quality assessment. Regulators want network adequacy. And the health plan sits in the middle, trying to align all these incentives without alienating any stakeholder.

The answer is not restricting choice. It is making the right choice the easy choice. Behavioral economics, not mandate. Nudge, not shove. Quality transparency, not gatekeeping.

This system does three things. First, it scores every provider across five quality domains using risk-adjusted outcomes, so the scores are fair to providers treating sicker populations. Second, it segments every member by persuadability profile, so interventions are targeted to the members most likely to respond. Third, it designs and measures behavioral nudges that steer members toward higher-quality, lower-cost providers while preserving their sense of autonomy.

---

## The Approach

Multi-dimensional provider quality scoring across outcomes, efficiency, appropriateness, patient experience, and care coordination. CMS-HCC risk adjustment ensures fair comparison across providers with different patient risk profiles. Peer benchmarking within specialty and market identifies true performance outliers.

Member persuadability segmentation classifies members into six behavioral profiles — cost sensitive, quality focused, convenience driven, passive, engaged advocate, and chronic high utilizer. Each segment responds to different nudge types through different channels. The nudge engine designs interventions using the EAST framework: Easy, Attractive, Social, Timely.

Every intervention is measured. Incremental switches over baseline are calculated. ROI is computed accounting for intervention cost, quality improvement, and sustained member retention. The system learns which nudges work for which segments and continuously optimizes the intervention mix.

Network adequacy is monitored against CMS standards across 40+ specialties. Gap analysis identifies geographic areas and specialty types where network expansion would yield the highest quality improvement and cost reduction. The output is a prioritized investment plan with projected ROI.

---

## Repository Structure

provider-network-optimizer
    src
        quality
            provider_scoring_model.py
            risk_adjustment.py
            peer_benchmarking.py
        cost
            episode_cost_predictor.py
            site_of_service_optimizer.py
            total_cost_of_care_model.py
        steering
            nudge_engine.py
            member_segmentation.py
            intervention_roi.py
        network
            network_adequacy_checker.py
            gap_analysis.py
    dashboards
        network_performance_dashboard.py
    main.py
    README.md
    IMPACT_REPORT.md
    requirements.txt
    LICENSE.md

---

## Key Design Decisions

**Why risk-adjusted quality scores?** Raw outcomes penalize providers treating sicker patients. A cardiologist at an academic medical center treating complex referrals would look worse than a community cardiologist treating healthy patients if you don't adjust for patient risk. CMS-HCC risk adjustment normalizes for the patient population each provider actually treats.

**Why persuadability segmentation?** Sending the same nudge to everyone wastes money on members who won't respond and misses members who would respond to a different approach. A cost-sensitive member with an HDHP responds to savings calculators. A passive member responds to defaults. An engaged advocate responds to quality data. Segment first, then nudge.

**Why measure incrementality?** Some members who switch after a nudge would have switched anyway. If you don't measure the baseline switch rate, you overstate intervention effectiveness and overinvest in nudges with low true ROI. Every campaign is measured against a control-equivalent baseline.

---

## Dependencies

numpy>=1.24.0
scipy>=1.10.0
pandas>=2.0.0
scikit-learn>=1.3.0
statsmodels>=0.14.0
matplotlib>=3.7.0
seaborn>=0.12.0
streamlit>=1.28.0

---

## Usage

from src.quality.provider_scoring_model import ProviderScoringModel
from src.quality.risk_adjustment import RiskAdjustment
from src.steering.nudge_engine import EASTFramework
from src.steering.member_segmentation import MemberSegmentation
from src.network.gap_analysis import GapAnalysis

Score providers with risk adjustment, segment members by persuadability, design targeted nudges using EAST framework, and identify network gaps with ROI-prioritized investment plans.

---

## Author

**Abhishek Gupta** — Data Science Consultant
UnitedHealth Group / CVS Health — Network Management

---



---
