# Portfolio Project Data — Mobile Money Fraud & Rule Flagging Gap Analysis

- **Category:** `data-analysis` (`Data Analytics`)
- **Accent Color:** `emerald`
- **Target Assets Folder:** `public/images/projects/mobile_money_fraud_rule/`
- **Required Local Images:** `banner.webp`, `slide01.webp` .. `slide15.webp`

## TypeScript Data (`ProjectCaseStudy`)

```typescript
{
  "id": "mobile-money-fraud-rule-flagging-gap-analysis",
  "code": "PRO-86 // DA-15",
  "title": "Mobile Money Fraud & Rule Flagging Gap Analysis",
  "category": "data-analysis",
  "categoryLabel": "Data Analytics",
  "year": "2026",
  "status": "Completed",
  "accentColor": "emerald",
  "repoUrl": "https://github.com/weztcy/Mobile-Money-Fraud-Rule-Flagging-Gap-Analysis",
  "license": "MIT License",
  "banner": "/images/projects/mobile_money_fraud_rule/banner.webp",
  "summary": "Audited 6.36M mobile money transactions to expose a 99.81% rule flagging gap and design a 97.50%-recall multi-signal fraud framework.",
  "projectDescription": "An end-to-end fraud analytics audit across 6,362,620 mobile money transactions combining Python statistical testing, lossless Star Schema engineering, and a dark-mode Power BI dashboard to uncover a 99.81% rule flagging blind spot and validate high-precision account-drain detection rules.",
  "architectureSummary": "Raw PaySim CSV -> Python Profiling & SciPy Statistical Testing -> Enriched Parquet & 5-Table Star Schema -> Power BI Semantic Model (16 DAX Measures) & 15-Slide Executive Deck",
  "techStack": [
    "Python",
    "Pandas",
    "NumPy",
    "SciPy",
    "PyArrow",
    "Power BI",
    "DAX",
    "Power Query",
    "Canva"
  ],
  "telemetryMatrix": {
    "projectType": "Hybrid Analytics (Python & Power BI)",
    "targetPlatform": "Power BI Desktop & Python Pipeline",
    "primaryDomain": "Mobile Money Fraud & Risk Analytics",
    "architecturePipeline": "Python ETL -> Star Schema -> Power BI PBIR",
    "testingAndAudit": "Verified",
    "projectStatus": "Completed",
    "projectYear": "2026"
  },
  "dataAnalyticsProjectInfo": {
    "projectType": "Rule Flagging Gap Audit & BI Dashboard",
    "developmentStatus": "Completed",
    "analysisYear": "2026",
    "dataDomain": "Mobile Money Financial Services",
    "projectCategory": "Data Analytics"
  },
  "dataAnalyticsBusinessContext": "Mobile money platforms process millions of rapid transactions daily, making overly narrow threshold rules prone to severe fraud leakage. Across 6.36M transactions and 8,213 confirmed fraud cases worth 12.06B, legacy flagging caught just 16 cases, leaving 99.81% unflagged without operational prioritization.",
  "dataAnalyticsAnalyticalObjectives": [
    {
      "title": "Quantify Rule Flagging Gap",
      "description": "Measure precision, recall, and financial exposure missed by the existing isFlaggedFraud mechanism across all 6.36 million transactions.",
      "targetMetric": "Precision, Recall & Missed Fraud Value"
    },
    {
      "title": "Isolate Channel & Nominal Exposure",
      "description": "Identify which transaction channels and monetary amount tiers concentrate confirmed fraud cases and financial losses.",
      "targetMetric": "Channel & Tier Loss Share (%)"
    },
    {
      "title": "Detect Behavioral & Temporal Signals",
      "description": "Evaluate full-balance account drain patterns, off-peak overnight spikes, and same-hour TRANSFER-to-CASH_OUT laundering chains.",
      "targetMetric": "Account Drain & Off-Peak Fraud Rate"
    },
    {
      "title": "Benchmark Multi-Signal Rules",
      "description": "Compare naive single-threshold rules against multi-signal account-drain criteria to maximize recall without analyst alert fatigue.",
      "targetMetric": "Simulated Recall >= 97.5% & Low FP"
    }
  ],
  "dataAnalyticsDatasetOverview": {
    "dataSource": "PaySim Mobile Money Transaction Simulator (PS_20174392719_1491204439457_log.csv)",
    "dataPeriod": "Steps 1–743 (743 Simulated Hours / 31 Days)",
    "recordsCount": "6,362,620 Records",
    "variablesCount": "11 Raw Variables (26 Enriched Columns)",
    "description": "Event-level synthetic mobile money transaction log spanning five channels (CASH_OUT, PAYMENT, CASH_IN, TRANSFER, DEBIT), transformed losslessly into an 11,688-row hourly channel fact table, an 8,213-row fraud case table, and three conformed Power BI dimensions."
  },
  "dataAnalyticsDataPreparation": [
    {
      "step": "01",
      "title": "Non-Destructive Schema & Integrity Audit",
      "description": "Validated 6,362,620 rows for nulls (0), exact or key duplicates (0), negative values (0), and self-transfers (0), preserving all 16 zero-amount CASH_OUT fraud records paired to blocked transfers.",
      "badge": "Integrity Audit"
    },
    {
      "step": "02",
      "title": "Merchant & Balance Error Tagging",
      "description": "Distinguished Merchant (M-prefix) from Customer (C-prefix) destinations across 2,151,495 zero-balance merchant rows and computed orig_balance_error and dest_balance_error features.",
      "badge": "Balance Validation"
    },
    {
      "step": "03",
      "title": "Behavioral & Temporal Feature Engineering",
      "description": "Derived day, hour_of_day, time_period, is_off_peak (00–06), is_account_drain, is_10m_cap, six ordered amount_tier buckets, and four-class detection_outcome labels.",
      "badge": "Feature Engineering"
    },
    {
      "step": "04",
      "title": "Lossless Star Schema Materialization",
      "description": "Aggregated 6.36M transactions into an 11,688-row fact_hourly_channel table plus an 8,213-row fact_fraud_cases drill-down table linked to dim_step, dim_channel, and dim_amount_tier with 0.00 sum variance.",
      "badge": "Star Schema"
    }
  ],
  "analyticalMethodology": {
    "summary": "Because transaction amounts exhibit severe right skewness and extreme class imbalance (0.1291% fraud), this audit combines confusion-matrix precision-recall benchmarking with non-parametric Mann-Whitney U, Chi-Square independence tests, and empirical rule simulations.",
    "methods": [
      {
        "name": "Confusion Matrix & Rule Benchmarking",
        "description": "Evaluated True Positives, False Positives, False Negatives, Precision, Recall, and Fraud Value Captured across the legacy rule and four candidate rule scenarios.",
        "badge": "Rule Evaluation"
      },
      {
        "name": "Mann-Whitney U Hypothesis Test",
        "description": "Tested monetary amount differences between confirmed fraud (median 441,423.44) and legitimate transactions (median 171,034.46) across 2,770,409 eligible-channel records.",
        "badge": "Non-Parametric"
      },
      {
        "name": "Chi-Square Independence Testing",
        "description": "Tested categorical associations for channel (TRANSFER vs CASH_OUT), account drain status, and off-peak hours (00–06 vs 07–23) against confirmed fraud incidence.",
        "badge": "Categorical Test"
      },
      {
        "name": "Point-Biserial Correlation & Chain Matching",
        "description": "Measured numeric feature correlations against isFraud (identifying oldbalanceOrg r = +0.3476) and matched 4,272 same-step TRANSFER and CASH_OUT fraud pairs.",
        "badge": "Signal Discovery"
      }
    ]
  },
  "analysisWorkflow": {
    "summary": "A 10-stage analytical pipeline progressing from business problem framing and large-scale Python profiling through statistical verification, Power BI semantic modeling, and executive reporting.",
    "steps": [
      {
        "stepNumber": "01",
        "phase": "Business Understanding",
        "title": "Problem Framing & KPI Specification",
        "description": "Defined the rule flagging gap problem, nine core fraud and recall KPIs, stakeholders, and synthetic simulation assumptions."
      },
      {
        "stepNumber": "02",
        "phase": "Data Understanding",
        "title": "Schema & Granularity Inspection",
        "description": "Cataloged 11 raw attributes, 6.35M unique originators, 2.72M unique recipients, and 743 hourly simulation steps across 5 channels."
      },
      {
        "stepNumber": "03",
        "phase": "Data Profiling",
        "title": "Quality & Anomaly Assessment",
        "description": "Profiled distributions, IQR upper outliers (338,078 rows), balance discrepancies, and the 16 zero-amount CASH_OUT fraud artifacts."
      },
      {
        "stepNumber": "04",
        "phase": "Data Cleaning",
        "title": "Non-Destructive Preservation",
        "description": "Retained all 6,362,620 records intact with explicit decimal parsing, entity-type separation, and zero-variance sum reconciliation."
      },
      {
        "stepNumber": "05",
        "phase": "Data Transformation",
        "title": "Feature Engineering & Star Schema",
        "description": "Built behavioral drain/tier features and exported 5 reconciled CSV tables feeding 6 active Power BI relationships."
      },
      {
        "stepNumber": "06",
        "phase": "Exploratory Analysis",
        "title": "Channel, Tier & Temporal EDA",
        "description": "Isolated 100% fraud concentration in TRANSFER and CASH_OUT, 86.76% loss share in 1M–10M, and off-peak overnight rate spikes."
      },
      {
        "stepNumber": "07",
        "phase": "Statistical Analysis",
        "title": "Hypothesis Tests & Rule Simulation",
        "description": "Executed Mann-Whitney U, three Chi-Square tests, and five empirical rule benchmarks demonstrating 97.50% recall via full-balance drain."
      },
      {
        "stepNumber": "08",
        "phase": "Data Visualization",
        "title": "Dark-Mode Power BI PBIP Dashboard",
        "description": "Programmatically generated a single-page 1920x1080 PBIR executive dashboard with 4 slicers, 5 KPI cards, 5 charts, and a fraud drill-down table."
      },
      {
        "stepNumber": "09",
        "phase": "Insight Generation",
        "title": "Risk & Root Cause Synthesis",
        "description": "Synthesized blind-spot root causes, alert-fatigue risks from naive thresholds, and multi-signal mitigation impacts."
      },
      {
        "stepNumber": "10",
        "phase": "Executive Reporting",
        "title": "15-Slide Presentation & Roadmap",
        "description": "Delivered a 15-slide executive deck and a phased 90-day shadow-mode calibration and deployment action plan."
      }
    ]
  },
  "dataAnalyticsPresentationSlides": [
    {
      "slideNumber": 1,
      "title": "Cover Slide: Mobile Money Fraud & Rule Flagging Gap Analysis",
      "imageUrl": "/images/projects/mobile_money_fraud_rule/slide01.webp"
    },
    {
      "slideNumber": 2,
      "title": "Executive Summary: Fraud Concentration & Mitigation Direction",
      "imageUrl": "/images/projects/mobile_money_fraud_rule/slide02.webp"
    },
    {
      "slideNumber": 3,
      "title": "Business Context & Problem Statement",
      "imageUrl": "/images/projects/mobile_money_fraud_rule/slide03.webp"
    },
    {
      "slideNumber": 4,
      "title": "Business Objectives & Analytical Questions",
      "imageUrl": "/images/projects/mobile_money_fraud_rule/slide04.webp"
    },
    {
      "slideNumber": 5,
      "title": "Dataset Overview & Analytical Scope",
      "imageUrl": "/images/projects/mobile_money_fraud_rule/slide05.webp"
    },
    {
      "slideNumber": 6,
      "title": "Data Quality & Preparation Pipeline",
      "imageUrl": "/images/projects/mobile_money_fraud_rule/slide06.webp"
    },
    {
      "slideNumber": 7,
      "title": "Analytical Methodology & Evaluation Framework",
      "imageUrl": "/images/projects/mobile_money_fraud_rule/slide07.webp"
    },
    {
      "slideNumber": 8,
      "title": "Overall Performance Overview & Channel Concentration Index",
      "imageUrl": "/images/projects/mobile_money_fraud_rule/slide08.webp"
    },
    {
      "slideNumber": 9,
      "title": "Key Findings I: Rule Flagging Gap & Channel Exposure",
      "imageUrl": "/images/projects/mobile_money_fraud_rule/slide09.webp"
    },
    {
      "slideNumber": 10,
      "title": "Key Findings II: Amount Tier Concentration & Account Drain",
      "imageUrl": "/images/projects/mobile_money_fraud_rule/slide10.webp"
    },
    {
      "slideNumber": 11,
      "title": "Key Findings III: Off-Peak Spike & Two-Stage Transfer Chain",
      "imageUrl": "/images/projects/mobile_money_fraud_rule/slide11.webp"
    },
    {
      "slideNumber": 12,
      "title": "Business Insights, Rule Scenario Comparison & Risk Implications",
      "imageUrl": "/images/projects/mobile_money_fraud_rule/slide12.webp"
    },
    {
      "slideNumber": 13,
      "title": "Strategic Recommendations & Phased Action Plan",
      "imageUrl": "/images/projects/mobile_money_fraud_rule/slide13.webp"
    },
    {
      "slideNumber": 14,
      "title": "Conclusion & Next Steps",
      "imageUrl": "/images/projects/mobile_money_fraud_rule/slide14.webp"
    },
    {
      "slideNumber": 15,
      "title": "Appendix: Statistical Tests, Definitions & Simulation Boundaries",
      "imageUrl": "/images/projects/mobile_money_fraud_rule/slide15.webp"
    }
  ],
  "dataAnalyticsKeyFindings": [
    {
      "metricValue": "99.81%",
      "metricLabel": "Unflagged Fraud Cases",
      "title": "Massive Legacy Rule Flagging Blind Spot",
      "description": "The existing isFlaggedFraud rule flagged only 16 of 8,213 confirmed fraud cases (0.1948% recall), allowing 8,197 fraud cases worth 11.98B (99.35% of fraud value) to evade alerting.",
      "impactTag": "Detection Gap"
    },
    {
      "metricValue": "100.0%",
      "metricLabel": "Two-Channel Concentration",
      "title": "All Fraud Isolated to TRANSFER and CASH_OUT",
      "description": "Confirmed fraud appears exclusively in CASH_OUT (4,116 cases; 0.1840% rate) and TRANSFER (4,097 cases; 0.7688% rate, 4.18x higher), while PAYMENT, CASH_IN, and DEBIT (56.46% of volume) record zero fraud.",
      "impactTag": "Channel Risk"
    },
    {
      "metricValue": "86.76%",
      "metricLabel": "1M–10M Fraud Loss Share",
      "title": "Extreme Monetary Loss Concentration in Upper Tiers",
      "description": "Transactions in the 1M–10M tier represent only 2.01% of total transaction count yet drive 10.46B (86.76%) of total fraud losses, with 287 cases hitting the exact 10M simulation cap (23.80% of fraud value).",
      "impactTag": "Financial Exposure"
    },
    {
      "metricValue": "97.55%",
      "metricLabel": "Account Drain Fraud Share",
      "title": "Full-Balance Drain Fingerprint Distinguishes Fraud",
      "description": "Out of 8,213 fraud cases, 8,012 (97.55%) empty the originator balance to zero versus 42.72% of legitimate eligible-channel transactions, and exact full-balance drain (oldbalanceOrg == amount) achieves 97.50% recall with 0 simulated false positives.",
      "impactTag": "Behavioral Signal"
    },
    {
      "metricValue": "4.62%",
      "metricLabel": "Off-Peak Fraud Rate",
      "title": "Overnight Hours Exhibit 61.9x Higher Fraud Rate",
      "description": "Fraud remains steady at 274–375 cases per hour across 24 hours even as legitimate traffic drops at night, pushing the 00:00–05:59 fraud rate to 4.6222% (peaking at 22.08% at 03:00) versus 0.0747% in the afternoon, alongside 4,272 same-hour TRANSFER-CASH_OUT pairs.",
      "impactTag": "Temporal Pattern"
    }
  ],
  "recommendationsAndConclusion": {
    "recommendations": [
      {
        "title": "Deploy Multi-Signal Account Drain Rules on Eligible Channels",
        "action": "Trigger step-up authentication or temporary holds on TRANSFER and CASH_OUT transactions where withdrawal ratio >= 99% and newbalanceOrig == 0, excluding zero-fraud channels (PAYMENT, CASH_IN, DEBIT).",
        "priority": "HIGH"
      },
      {
        "title": "Add Dedicated Monitoring for High-Value >= 1M & 10M Cap Transfers",
        "action": "Create targeted alerts for TRANSFER >= 1M—specifically catching accounts with oldbalanceOrg > 10M sending exact 10M amounts—to cover the 205 high-value fraud cases (~1.51B) that do not drain accounts completely.",
        "priority": "HIGH"
      },
      {
        "title": "Enforce Off-Peak Velocity & Two-Stage Chain Controls",
        "action": "Apply cooling-off holds or velocity limits on CASH_OUT withdrawals matching incoming TRANSFER amounts within the same 1-hour step, tightening sensitivity during the 00:00–05:59 off-peak window.",
        "priority": "MEDIUM"
      },
      {
        "title": "Run 14–30 Day Shadow-Mode Production Calibration",
        "action": "Execute all candidate rules passively on live production logs prior to automated blocking to calibrate real-world false-positive rates, customer friction, and alert-to-investigation workloads.",
        "priority": "STRATEGIC"
      }
    ],
    "conclusion": "Replacing narrow threshold alerting with a multi-signal framework combining channel eligibility, high-tier monitoring, full-balance drain detection, and off-peak chain checks closes the 99.81% flagging blind spot. Backtesting in shadow mode ensures 97.50%+ recall gains transfer safely to live operations."
  },
  "dataAnalyticsSupportingFiles": [
    {
      "name": "01_profile_data.py",
      "format": "PY"
    },
    {
      "name": "02_clean_transform_analyze.py",
      "format": "PY"
    },
    {
      "name": "Mobile_Money_Fraud_Rule_Flagging_Gap_Analysis.pbip",
      "format": "PBIP"
    },
    {
      "name": "Mobile_Money_Fraud_Rule_Flagging_Gap_Analysis.pptx",
      "format": "PPTX"
    },
    {
      "name": "paysim_fact_hourly_channel.csv",
      "format": "CSV"
    },
    {
      "name": "paysim_fact_fraud_cases.csv",
      "format": "CSV"
    },
    {
      "name": "01–10 Workflow Reports (reports/)",
      "format": "MD"
    }
  ]
}
```
