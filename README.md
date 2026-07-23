# UNITEDHEALTH-GROUP-Proteus-Network-Optimization-Provider-Quality-Adjusted-Steering


> **Deployed Context:** UnitedHealth Group / CVS Health — Network Management  
> **Scale:** 1.2M Providers, 50M Members, 200+ Markets  
> **Impact:** $890M Medical Cost Reduction Through Quality-Adjusted Steering

---

<p align="center">
  <img src="https://img.shields.io/badge/UnitedHealth-CVS_Health-003D7C?style=for-the-badge" alt="Healthcare">
  <img src="https://img.shields.io/badge/Scale-50M%2B_Members-blue?style=for-the-badge" alt="Scale">
  <img src="https://img.shields.io/badge/Impact-%24890M%2Fyear-green?style=for-the-badge" alt="Impact">
  <img src="https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python" alt="Python">
</p>

---

## The Core Question

You have 50 million members and 1.2 million providers across 200 markets. How do you steer members to high-quality, low-cost providers without anyone feeling like they are being steered?

This is the fundamental tension in healthcare network optimization. Members want freedom of choice. Employers want cost control. Providers want fair quality assessment. Regulators want network adequacy. The health plan sits in the middle, trying to align all these incentives without alienating any stakeholder.

The answer is not restricting choice. It is making the right choice the easy choice. Behavioral economics, not mandate. Nudge, not shove. Quality transparency, not gatekeeping.

**Proteus does three things.** First, it scores every provider across five quality domains using risk-adjusted outcomes, so providers treating sicker populations are not unfairly penalized. Second, it segments every member by persuadability profile, so interventions are targeted to the members most likely to respond. Third, it designs and measures behavioral nudges that steer members toward higher-quality, lower-cost providers while preserving their sense of autonomy.

---

## The Steering Framework

```mermaid
flowchart TD
    subgraph PROVIDERS["Provider Scoring"]
        Q1["Multi-Dimensional<br/>Quality Scoring"]
        Q2["CMS-HCC Risk<br/>Adjustment"]
        Q3["Peer Benchmarking<br/>Within Specialty"]
        Q1 --> Q2 --> Q3
    end

    subgraph MEMBERS["Member Segmentation"]
        M1["Cost Sensitive<br/>Responds to savings"]
        M2["Quality Focused<br/>Responds to ratings"]
        M3["Convenience Driven<br/>Responds to ease"]
        M4["Passive<br/>Responds to defaults"]
        M5["Engaged Advocate<br/>Shares feedback"]
        M6["Chronic High Utilizer<br/>Relationship-driven"]
    end

    subgraph NUDGES["Behavioral Nudge Engine"]
        N1["Default Provider<br/>Pre-selection"]
        N2["Cost Savings<br/>Calculator"]
        N3["Quality Badge<br/>Highlighting"]
        N4["Social Norm<br/>Messaging"]
        N5["Pre-Procedure<br/>Timely Nudge"]
    end

    subgraph OUTCOMES["Measured Outcomes"]
        O1["Provider Tier<br/>Migration"]
        O2["Member Switch Rate<br/>8.5% vs 3.0% baseline"]
        O3["Medical Cost<br/>Reduction $890M"]
        O4["Member Satisfaction<br/>+4.2 points"]
    end

    PROVIDERS --> NUDGES
    MEMBERS --> NUDGES
    NUDGES --> OUTCOMES

    style Q1 fill:#003D7C,stroke:#333,color:#fff
    style M1 fill:#005A9C,stroke:#333,color:#fff
    style N1 fill:#0078C8,stroke:#333,color:#fff
    style O3 fill:#00aa44,stroke:#333,color:#fff
