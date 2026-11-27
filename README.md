# Mobile Money Fraud & Rule Flagging Gap Analysis

![Project Banner](screenshots/banner.webp)

![Project Type](https://img.shields.io/badge/Project_Type-Hybrid_Analytics-blue)
![Primary Language](https://img.shields.io/badge/Primary_Language-Python_%7C_DAX-blue)
![Analytics Tools](https://img.shields.io/badge/Analytics_Tools-Power_BI_%7C_SciPy-orange)
![Data Processing](https://img.shields.io/badge/Data_Processing-Pandas_%7C_NumPy_%7C_Power_Query-informational)
![Visualization Tools](https://img.shields.io/badge/Visualization_Tools-Power_BI_Charts-purple)
![Dashboard Platform](https://img.shields.io/badge/Dashboard_Platform-Power_BI_Desktop-orange)
![Dataset Format](https://img.shields.io/badge/Dataset_Format-CSV_%2F_Parquet-green)
![Project Status](https://img.shields.io/badge/Project_Status-Completed-success)
![Project Year](https://img.shields.io/badge/Project_Year-2026-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)

## Project Overview

This project audits rule-based fraud detection effectiveness across 6,362,620 simulated mobile money transactions totaling 1,144.39 billion in transaction value over 743 hourly steps (31 days). Using Python for large-scale profiling, statistical hypothesis testing, and Star Schema engineering alongside a native Microsoft Power BI project (`.pbip`) for interactive reporting, the analysis quantifies why the legacy `isFlaggedFraud` rule misses 99.81% of confirmed fraud cases and designs a high-precision multi-signal replacement framework.

## Business Understanding

High-velocity mobile money platforms process millions of transfers, cash-outs, deposits, merchant payments, and debit operations every month. When automated fraud controls rely on overly narrow threshold rules, confirmed fraudulent transactions pass undetected without triggering review queues or automated blocks. Initial inspection of the PaySim transaction log revealed 8,213 confirmed fraud cases totaling 12.06 billion in exposure, yet the existing `isFlaggedFraud` mechanism flagged only 16 transactions (77.79 million), leaving 8,197 fraud cases and 99.35% of fraudulent value unflagged.

- **Business Problem:** Existing rule-based flagging captures only 0.1948% of fraud volume and 0.6452% of fraud value, creating a massive operational blind spot while naive threshold expansions risk overwhelming analysts with false positives.
- **Project Objectives:** Quantify the precision-recall gap of `isFlaggedFraud`, isolate fraud concentration across channels and amount tiers, uncover temporal and account-drain behavioral fingerprints, and validate multi-signal rule alternatives.
- **Key Analytical Questions:**
  1. How effectively does `isFlaggedFraud` capture actual fraud cases and financial exposure?
  2. Which transaction channels and amount tiers concentrate the highest fraud volume and monetary loss?
  3. How do off-peak hours (00:00–05:59) and two-stage `TRANSFER` to `CASH_OUT` chains alter fraud risk?
  4. Can full-balance account drain indicators (`oldbalanceOrg == amount` and `newbalanceOrig == 0`) close the detection gap without generating operational alert fatigue?

## Dataset & Data Sources

The primary source is the PaySim synthetic mobile money transaction log containing 6,362,620 individual events across 11 raw attributes and 743 hourly simulation steps (30 full 24-hour days plus 23 hours on Day 31). To preserve data integrity and optimize Power BI VertiPaq performance, the raw CSV is transformed into a full enriched Parquet archive and a reconciled 5-table Star Schema in `dataset/`. Note that the two oversized files (`PS_20174392719_1491204439457_log.csv` at 470.67 MB and `paysim_cleaned_enriched.parquet` at 316.05 MB) are retained locally and excluded from Git tracking via `.gitignore` to comply with GitHub's 100 MB file limit.

| Dataset | Source | Period | Rows | Columns | Format |
|---|---|---|---|---|---|
| `PS_20174392719_1491204439457_log.csv` | PaySim Mobile Money Simulator | Steps 1–743 (31 Days) | 6,362,620 | 11 | CSV (Gitignored) |
| `paysim_cleaned_enriched.parquet` | Python Cleaning & Feature Pipeline | Steps 1–743 (31 Days) | 6,362,620 | 26 | Parquet (Gitignored) |
| [paysim_fact_hourly_channel.csv](dataset/paysim_fact_hourly_channel.csv) | Lossless Star Schema Aggregation | Steps 1–743 (31 Days) | 11,688 | 17 | CSV |
| [paysim_fact_fraud_cases.csv](dataset/paysim_fact_fraud_cases.csv) | Filtered Confirmed Fraud Subset | Steps 1–743 (31 Days) | 8,213 | 22 | CSV |
| [paysim_dim_step.csv](dataset/paysim_dim_step.csv) | Derived Temporal Dimension | Steps 1–743 (31 Days) | 743 | 9 | CSV |
| [paysim_dim_channel.csv](dataset/paysim_dim_channel.csv) | Transaction Channel Lookup | Static Reference | 5 | 4 | CSV |
| [paysim_dim_amount_tier.csv](dataset/paysim_dim_amount_tier.csv) | Nominal Amount Tier Lookup | Static Reference | 6 | 4 | CSV |

## Tech Stack

| Category | Technology | Purpose |
|---|---|---|
| Programming Language | Python | Automated profiling, cleaning, feature engineering, statistical testing, and PBIP generation |
| Data Processing | Pandas, NumPy, PyArrow | Vectorized ingestion of 6.36M records, balance reconciliation, Parquet serialization, and Star Schema export |
| Statistical Analysis | SciPy | Non-parametric Mann-Whitney U tests, Chi-Square independence tests, and Pearson correlations |
| BI & Semantic Modeling | Microsoft Power BI Desktop, DAX, Power Query M | Native `.pbip` semantic model (`model.bim`) with 6 active relationships and 16 DAX measures |
| Visualization & Design | Power BI PBIR, Canva | Dark-mode single-page interactive dashboard (`1920x1080`) and 15-slide executive presentation deck |
| Data Storage | CSV, Apache Parquet | Raw ingestion, columnar analytical storage, and compact VertiPaq-ready Star Schema tables |

## Analytical Workflow

The analysis follows a structured 10-stage analytical lifecycle documented across dedicated workflow reports in `reports/`:

| No. | Workflow | Status | Documentation |
|---|---|---|---|
| 1 | Business Understanding | Mandatory (Completed) | [01. Business Understanding.md](reports/01.%20Business%20Understanding.md) |
| 2 | Data Understanding & Inspection | Mandatory (Completed) | [02. Data Understanding.md](reports/02.%20Data%20Understanding.md) |
| 3 | Data Profiling & Quality Assessment | Mandatory (Completed) | [03. Data Profiling & Quality Assessment.md](reports/03.%20Data%20Profiling%20&%20Quality%20Assessment.md) |
| 4 | Data Cleaning | Conditional (Completed) | [04. Data Cleaning.md](reports/04.%20Data%20Cleaning.md) |
| 5 | Data Transformation & Preparation | Conditional (Completed) | [05. Data Transformation.md](reports/05.%20Data%20Transformation.md) |
| 6 | Exploratory Data Analysis (EDA) | Mandatory (Completed) | [06. Exploratory Data Analysis.md](reports/06.%20Exploratory%20Data%20Analysis.md) |
| 7 | Statistical Analysis | Conditional (Completed) | [07. Data Analysis.md](reports/07.%20Data%20Analysis.md) |
| 8 | Data Visualization | Mandatory (Completed) | [08. Data Visualization.md](reports/08.%20Data%20Visualization.md) |
| 9 | Insight Generation & Interpretation | Mandatory (Completed) | [09. Business Insights & Recommendations.md](reports/09.%20Business%20Insights%20&%20Recommendations.md) |
| 10 | Reporting & Business Recommendation | Mandatory (Completed) | [10. Data Analysis Presentation.md](reports/10.%20Data%20Analysis%20Presentation.md) |

## Data Cleaning

Data cleaning followed a strictly non-destructive strategy implemented in [02_clean_transform_analyze.py](script/02_clean_transform_analyze.py). Profiling via [01_profile_data.py](script/01_profile_data.py) confirmed 100% schema completeness with zero missing values, zero exact or key duplicates, zero negative monetary values, and zero self-transfers (`nameOrig == nameDest`), meaning no rows were deleted or winsorized.

| Issue ID | Identified Condition | Affected Rows | Cleaning & Preservation Action |
|---|---|---|---|
| DQ-01 | Missing or null fields across all 11 attributes | 0 rows | Verified zero nulls; enforced explicit `"en-US"` decimal parsing in Power Query M |
| DQ-02 | Exact or composite-key duplicates | 0 rows | Verified zero duplicates across `(step, type, amount, nameOrig, nameDest)` |
| DQ-03 | Zero-amount `CASH_OUT` transactions (`amount == 0.0`) | 16 rows | Retained and flagged; all 16 are `isFraud = 1` paired to the 16 `isFlaggedFraud = 1` steps |
| DQ-04 | Zero destination balances on Merchant accounts (`M...`) | 2,151,495 rows | Retained and tagged via `dest_entity_type = Merchant` to prevent false balance anomalies |
| DQ-05 | Originator/destination balance equation discrepancies | 3,782,997 / 3,315,022 rows | Retained and quantified via `orig_balance_error` and `dest_balance_error` features |
| DQ-06 | Upper-fence `amount` outliers up to 92.45M | 338,078 rows | Preserved intact; segmented into 6 tiers and flagged with `is_10m_cap` for 10M fraud caps |

1. Verified schema types, null counts, duplicates, and non-negativity against the raw CSV without modifying the original source file.
2. Preserved all 16 zero-amount `CASH_OUT` fraud records and 338,078 upper-tail transactions so fraud exposure and rule-blocking artifacts remained 100% intact.
3. Reconciled row counts (6,362,620), total volume (1,144,392,944,759.77), confirmed fraud cases (8,213), fraud value (12,056,415,427.84), and flagged cases (16) with zero variance between raw and cleaned outputs.

## Data Transformation & Preparation

To support both statistical modeling in Python and sub-second VertiPaq responsiveness in Power BI without loading 6.35 million high-cardinality `nameOrig` strings into memory, the cleaned dataset was enriched with behavioral features and aggregated losslessly into a Star Schema.

| Artifact / Feature | Logic / Grain | Analytical Purpose |
|---|---|---|
| `day`, `hour_of_day`, `time_period`, `is_off_peak` | `((step - 1) // 24) + 1`, `(step - 1) % 24`, 4 daily blocks (`00–05` off-peak) | Enables 31-day trend analysis and 24-hour off-peak risk comparison |
| `is_account_drain` | `(oldbalanceOrg > 0) & (newbalanceOrig == 0)` | Captures originator balance depletion characteristic of 97.55% of fraud |
| `amount_tier` | 6 ordered buckets (`<= 10K` through `> 10M`) | Evaluates the 200K rule boundary and loss concentration in `1M–10M` |
| `detection_outcome` | `Detected (TP)`, `Missed Fraud (FN)`, `False Alarm (FP)`, `Legitimate (TN)` | Maps confusion-matrix outcomes directly in visual tables and DAX measures |
| `fact_hourly_channel` | Aggregated grain: `step x type x amount_tier x isFraud x isFlaggedFraud` (11,688 rows) | Preserves 100% additive KPIs across all 6.36M transactions in a compact table |
| `fact_fraud_cases` | Transaction-level grain for all 8,213 `isFraud = 1` records | Supports granular account-level drill-down on the Power BI dashboard |

1. Engineered temporal, balance-discrepancy, account-drain, cap-limit (`is_10m_cap`), and confusion-outcome attributes across all 6,362,620 rows.
2. Built conformed dimension tables ([paysim_dim_step.csv](dataset/paysim_dim_step.csv), [paysim_dim_channel.csv](dataset/paysim_dim_channel.csv), [paysim_dim_amount_tier.csv](dataset/paysim_dim_amount_tier.csv)) with explicit `sort_order` keys.
3. Validated referential integrity across all 6 active `1:*` Star Schema relationships and 16 DAX measures defined in [model.bim](dashboard/power_bi/Mobile_Money_Fraud_Rule_Flagging_Gap_Analysis.SemanticModel/model.bim).

## Statistical Analysis

Formal non-parametric and categorical tests were executed in [02_clean_transform_analyze.py](script/02_clean_transform_analyze.py) (stored in [analysis_results.json](script/analysis_results.json)) because transaction amounts exhibit extreme right skewness (skewed by high-value transfers up to 92.45M). In addition, five empirical rule scenarios were benchmarked across the full 6,362,620-transaction population.

| Test / Benchmark | Comparison / Rule Condition | Statistic / Metric | Result |
|---|---|---|---|
| Mann-Whitney U Test | Fraud (`median 441,423.44`) vs. Legitimate (`median 171,034.46`) in eligible channels | `U = 15,502,887,890`, `p < 1e-300` | Statistically significant higher fraud amounts |
| Chi-Square (`type` vs. `isFraud`) | `TRANSFER` (`0.7688%`) vs. `CASH_OUT` (`0.1840%`) | `chi2 = 4,978.64`, `dof = 1`, `p < 1e-300` | `TRANSFER` carries `4.18x` higher fraud rate |
| Chi-Square (`account_drain` vs. `isFraud`) | Fraud drain (`97.55%`) vs. Legitimate drain (`42.72%`) in eligible channels | `chi2 = 10,048.71`, `dof = 1`, `p < 1e-300` | Strongest behavioral separation signal |
| Chi-Square (`off_peak` vs. `isFraud`) | Hours `00–06` (`4.4585%`) vs. Hours `07–23` (`0.0924%`) across all tx | `chi2 = 78,303.61`, `dof = 1`, `p < 1e-300` | `48.2x` higher fraud incidence during off-peak hours |
| Baseline Rule (`isFlaggedFraud == 1`) | Existing simulator flagging rule | `16 TP`, `0 FP`, `8,197 FN` | `100.0%` precision, `0.1948%` recall (`0.6452%` value) |
| Threshold Only (`TRANSFER > 200K`) | Naive amount threshold on transfers | `2,740 TP`, `406,370 FP` | `0.6697%` precision, `33.36%` recall (severe alert fatigue) |
| `Exact Full-Balance Drain` | `TRANSFER`/`CASH_OUT` where `oldbalanceOrg == amount` and `newbalanceOrig == 0` | `8,008 TP`, `0 FP`, `205 FN` | `100.0%` simulated precision, `97.50%` recall (`87.48%` value) |

```python
# Empirical rule scenario evaluation from script/02_clean_transform_analyze.py
exact_full_drain = (
    (df["type"].isin(["TRANSFER", "CASH_OUT"]))
    & (df["oldbalanceOrg"] > 0)
    & (df["newbalanceOrig"] == 0)
    & ((df["oldbalanceOrg"] - df["amount"]).abs() < 0.01)
)
# Yields 8,008 TP, 0 FP, 205 FN (97.5040% recall, 87.4837% fraud value captured)
```

## Data Dictionary

| Field | Data Type | Description |
|---|---|---|
| `step` | Integer (`int32`) | Relative simulation hour (`1` to `743`, covering 31 days) |
| `type` | String (`category`) | Transaction channel (`CASH_OUT`, `PAYMENT`, `CASH_IN`, `TRANSFER`, `DEBIT`) |
| `amount` | Float (`float64`) | Transaction monetary amount in simulation units |
| `nameOrig` | String | Originator customer account identifier (`C...` prefix, 6,353,307 unique) |
| `oldbalanceOrg` | Float (`float64`) | Originator balance prior to transaction |
| `newbalanceOrig` | Float (`float64`) | Originator balance immediately after transaction |
| `nameDest` | String | Destination identifier (`C...` for Customer, `M...` for Merchant; 2,722,362 unique) |
| `oldbalanceDest` | Float (`float64`) | Destination balance prior to transaction (`0.0` for all `M...` merchants) |
| `newbalanceDest` | Float (`float64`) | Destination balance after transaction (`0.0` for all `M...` merchants) |
| `isFraud` | Binary (`int8`) | Confirmed fraud ground-truth flag (`1` = Fraud, `0` = Legitimate) |
| `isFlaggedFraud` | Binary (`int8`) | Legacy rule-based system alert flag (`1` = Flagged, `0` = Unflagged) |
| `is_account_drain` | Binary (`int8`) | Derived flag indicating `oldbalanceOrg > 0` and `newbalanceOrig == 0` |
| `amount_tier` | String (`category`) | Six ordered monetary buckets (`1. <= 10K` through `6. > 10M`) |
| `detection_outcome` | String | Rule outcome classification (`Detected (TP)`, `Missed Fraud (FN)`, `False Alarm (FP)`, `Legitimate (TN)`) |

## Data Pipeline & ETL

The reproducible Python-to-Power BI pipeline separates heavy row-level profiling and statistical computation from lightweight semantic modeling, ensuring full numerical reconciliation across every stage.

```mermaid
flowchart TD
    A["Raw PaySim CSV (6,362,620 rows x 11 cols)"] --> B["01_profile_data.py -> profile_summary.json"]
    A --> C["02_clean_transform_analyze.py"]
    C --> D["paysim_cleaned_enriched.parquet (6.36M rows)"]
    C --> E["analysis_results.json (Tests & Rule Scenarios)"]
    C --> F["Star Schema CSVs (fact_hourly_channel, fact_fraud_cases, 3 dims)"]
    F --> G["generate_pbip.py -> Power BI .pbip (model.bim + PBIR)"]
    G --> H["Power BI Dark-Mode Executive Dashboard (1920x1080)"]
```

1. **Ingestion & Profiling:** [01_profile_data.py](script/01_profile_data.py) reads the raw CSV with explicit memory-typed columns and exports [profile_summary.json](script/profile_summary.json).
2. **Feature Engineering & Testing:** [02_clean_transform_analyze.py](script/02_clean_transform_analyze.py) computes balance errors, drain indicators, amount tiers, statistical hypothesis tests, and rule scenario benchmarks into [analysis_results.json](script/analysis_results.json).
3. **Star Schema Materialization:** The same script outputs five reconciled CSVs (`fact_hourly_channel`, `fact_fraud_cases`, `dim_step`, `dim_channel`, `dim_amount_tier`) into `dataset/`.
4. **Semantic Model & PBIR Generation:** [generate_pbip.py](dashboard/power_bi/generate_pbip.py) programmatically constructs the Power BI `.pbip` project, Power Query M expressions, 6 active relationships, 16 DAX measures, and dark-mode PBIR visual definitions.

## Dashboard

The single-page dark-mode Power BI executive dashboard gives risk managers, anti-fraud analysts, and rule engineers immediate visibility into rule flagging leakage, channel concentration, amount-tier exposure, off-peak temporal anomalies, and top unflagged fraud cases.

![Mobile Money Fraud & Rule Flagging Gap Analysis Power BI Dashboard](dashboard/exports/dashboard_power_bi_16x9.png)

Designed on a `1920 x 1080` (`16:9`) canvas using the custom dark theme ([theme_dark_executive.json](dashboard/power_bi/theme_dark_executive.json)), the dashboard places the title banner and four global dropdown slicers across the header, followed by five top-row KPI cards, three middle-row analytical charts (daily trends, channel flagging gap, and 24-hour cycle), two bottom-left amount-tier visuals paired with a transaction-level fraud drill-down table, and two footer insight/methodology summary panels.

**Key Performance Indicators (KPIs):**
- **Total Transactions (`Total Transaksi`):** `6,362,620` transactions across 31 simulated days (`1,144.39B` total volume).
- **Total Fraud Cases (`Total Kasus Fraud`):** `8,213` confirmed fraudulent transactions (`0.13%` overall fraud rate).
- **Fraud Value (`Nilai Fraud (Miliar)`):** `12.06B` in confirmed fraud value (`1.05%` of total platform transaction value).
- **Existing Rule Recall (`Recall Aturan Eksisting (%)`):** `0.19%` (`16` flagged cases out of `8,213`, capturing only `0.65%` of fraud value).
- **Unflagged Fraud Cases (`Fraud Lolos Deteksi`):** `8,197` missed fraud cases (`99.81%` leakage totaling `11.98B` in unflagged exposure).

**Interactive Features & Slicers:**
- **Channel Type Slicer (`Tipe Kanal`):** Filters all visuals across `TRANSFER`, `CASH_OUT`, `CASH_IN`, `PAYMENT`, and `DEBIT`.
- **Time Period Slicer (`Periode Waktu`):** Isolates `Dini Hari (00-05)`, `Pagi (06-11)`, `Siang-Sore (12-17)`, and `Malam (18-23)`.
- **Amount Tier Slicer (`Tier Nominal`):** Segments transactions across all 6 ordered buckets from `<= 10K` to `> 10M`.
- **Week Slicer (`Minggu`) & Cross-Visual Filtering:** Filters weekly cohorts (`Minggu 1`–`Minggu 5`) while enabling bidirectional cross-filtering between charts and the top fraud cases table (`fact_fraud_cases`).

**Deliverable & Access Links:**
- **Power BI Project Entry Point:** [Mobile_Money_Fraud_Rule_Flagging_Gap_Analysis.pbip](dashboard/power_bi/Mobile_Money_Fraud_Rule_Flagging_Gap_Analysis.pbip)
- **PBIP Programmatic Generator:** [generate_pbip.py](dashboard/power_bi/generate_pbip.py)
- **Tabular Semantic Model:** [model.bim](dashboard/power_bi/Mobile_Money_Fraud_Rule_Flagging_Gap_Analysis.SemanticModel/model.bim)
- **Dark-Mode Executive Theme:** [theme_dark_executive.json](dashboard/power_bi/theme_dark_executive.json)

## Data Visualizations

The analytical storytelling and statistical evidence are structured across 15 presentation slides (`Slide 01` through `Slide 15`) exported from the executive deck to guide stakeholders from problem framing through rule-engineering action plans:

### Slide 01 — Cover Slide: Mobile Money Fraud & Rule Flagging Gap Analysis

![Slide 01 — Cover Slide](screenshots/Slide%2001.webp)

The opening cover slide establishes the project title, analysis year (`2026`), and authorship in a high-contrast dark executive theme (`#0B1120`). It frames the scope of the audit around mobile money fraud exposure and rule-based flagging effectiveness before transitioning into quantitative findings.

### Slide 02 — Executive Summary: Fraud Concentration & Mitigation Direction

![Slide 02 — Executive Summary](screenshots/Slide%2002.webp)

This executive overview synthesizes the core diagnostic thesis: the primary operational failure lies not in identifying fraud signals, but in translating known risk patterns into operational flags. Four summary KPI tiles highlight 100% fraud concentration in two channels (`TRANSFER` and `CASH_OUT`), primary loss concentration in the `1M–10M` tier, elevated off-peak risk (`00–05`), and the two-stage `TRANSFER -> CASH_OUT` chain, establishing multi-signal tiered review as the mitigation path.

### Slide 03 — Business Context & Problem Statement

![Slide 03 — Business Context & Problem Statement](screenshots/Slide%2003.webp)

A process flow diagram maps incoming mobile money transactions through existing flagging rules to the review/block stage, isolating where control leakage occurs. Because legacy rules fail to evaluate combined behavioral patterns, 8,197 confirmed fraud cases totaling 11.98 billion bypass alerts and settle as apparently legitimate individual transactions.

### Slide 04 — Business Objectives & Analytical Questions

![Slide 04 — Business Objectives & Analytical Questions](screenshots/Slide%2004.webp)

Four structured objective cards define the investigation's analytical mandate: measuring the exact flagging coverage gap by channel, mapping monetary exposure across nominal tiers and balance behaviors, identifying temporal and sequential fraud signals, and evaluating precision-recall trade-offs across candidate rule combinations.

### Slide 05 — Dataset Overview & Analytical Scope

![Slide 05 — Dataset Overview & Analytical Scope](screenshots/Slide%2005.webp)

This scope summary details the 6.36 million PaySim transaction rows, 11 core variables, 5 transaction types, and 31-day simulation horizon (`743` hourly steps). It explicitly positions the synthetic dataset as a behavioral validation benchmark for control design rather than a direct estimate of live production losses, while defining the unit of analysis as individual events plus short-window sequential chains.

### Slide 06 — Data Quality & Preparation Pipeline

![Slide 06 — Data Quality & Preparation Pipeline](screenshots/Slide%2006.webp)

A four-step preparation pipeline illustrates schema validation, integrity auditing, feature engineering (`amount_tier`, hour mapping, and balance drain ratio), and target/scenario labeling. Summary quality badges confirm zero critical nulls and zero duplicates, establishing analytical readiness before statistical testing.

### Slide 07 — Analytical Methodology & Evaluation Framework

![Slide 07 — Analytical Methodology & Evaluation Framework](screenshots/Slide%2007.webp)

Three methodology pillars explain why extreme class imbalance (`0.1291%` fraud) requires Precision-Recall evaluation rather than raw accuracy, why non-parametric tests (Mann-Whitney U and Chi-Square) are used on heavily right-skewed amounts, and how multi-signal rule simulations balance automated blocking precision against manual review capacity.

### Slide 08 — Overall Performance Overview & Channel Concentration Index

![Slide 08 — Overall Performance Overview](screenshots/Slide%2008.webp)

Four headline metric cards summarize macro platform performance (`6.36M` transactions, `0.13%` fraud rate, `1.14T` total value, and `99.81%` unflagged fraud), paired with a normalized channel concentration index chart. The chart visually demonstrates that aggregate platform KPIs mask acute risk concentration inside `TRANSFER` and `CASH_OUT` while `PAYMENT`, `DEBIT`, and `CASH_IN` remain completely fraud-free.

### Slide 09 — Key Findings I: Rule Flagging Gap & Channel Exposure

![Slide 09 — Key Findings I](screenshots/Slide%2009.webp)

A horizontal distribution bar chart confirms that 100% of confirmed fraud occurs in `TRANSFER` (`4,097` cases) and `CASH_OUT` (`4,116` cases), while `99.81%` of all fraud events go unflagged (`16` flagged out of `8,213`). The slide concludes that channel membership should act as an upstream eligibility gate combined with amount and behavioral signals rather than a standalone alert trigger.

### Slide 10 — Key Findings II: Amount Tier Concentration & Account Drain

![Slide 10 — Key Findings II](screenshots/Slide%2010.webp)

Horizontal loss-share bars show that the `1M–10M` tier accounts for `86.76%` (`10.46B`) of total fraud losses and `200K–1M` adds `11.39%` (`1.37B`), whereas transactions above `10M` record `0.00%` fraud. Alongside this concentration, `97.55%` of fraud transactions drain the originator's remaining balance to zero (`newbalanceOrig == 0`), establishing a primary behavioral fingerprint.

### Slide 11 — Key Findings III: Off-Peak Temporal Spike & Two-Stage Transfer Chain

![Slide 11 — Key Findings III](screenshots/Slide%2011.webp)

A dual-series 24-hour index line chart contrasts legitimate transaction volume peaking during daytime/evening hours against fraud incidence surging during `00:00–05:59` (`4.62%` fraud rate, peaking at `22.08%` at `03:00`). Paired with a `TRANSFER -> CASH_OUT` flow diagram highlighting `4,272` exact `(step, amount)` matches within a 1-hour window, the slide demonstrates how temporal and sequential context sharpens weak single-event signals.

### Slide 12 — Business Insights, Rule Scenario Comparison & Risk Implications

![Slide 12 — Business Insights & Risk Implications](screenshots/Slide%2012.webp)

A grouped bar chart compares Precision, Recall, and F1 performance across the legacy rule, single-threshold rules, and multi-signal rules, supported by financial, operational, and risk cards. While naive threshold rules (`TRANSFER > 200K`) flood operations with `406,370` false positives (`0.67%` precision), multi-signal rules close the blind spot without mass blocking.

### Slide 13 — Strategic Recommendations & Phased Action Plan

![Slide 13 — Strategic Recommendations & Action Plan](screenshots/Slide%2013.webp)

A three-phase 90-day implementation roadmap outlines rapid calibration and shadow-mode telemetry (`0–30 days`), controlled pilot deployment with tiered review and whitelisting (`31–60 days`), and high-confidence automation with drift governance (`61–90 days`). The priority composite rule combines eligible channels, `1M–10M` exposure, full-balance drain (`97.55%`), off-peak monitoring (`00–05`), and `TRANSFER -> CASH_OUT` chaining.

### Slide 14 — Conclusion & Next Steps

![Slide 14 — Conclusion & Next Steps](screenshots/Slide%2014.webp)

The conclusion slide distills the strategic shift from single-threshold alerting to multi-signal decisioning, targeting higher fraud recall, lower false-positive review burden, and reduced financial loss exposure. Immediate next steps emphasize backtesting on live production traffic, establishing weekly baselines, and running shadow mode prior to staged enforcement.

### Slide 15 — Appendix: Statistical Tests, Definitions & Simulation Boundaries

![Slide 15 — Appendix](screenshots/Slide%2015.webp)

The closing reference table documents the formal statistical tests (`Mann-Whitney U`, `Kruskal-Wallis`/`Chi-Square`), imbalance evaluation metrics (`Precision`, `Recall`, `F1`, `PR-AUC`), the `drain ratio` formula, the `<60 minute` `TRANSFER -> CASH_OUT` chain window, and the simulation boundary warning against treating synthetic associations as live production calibration without shadow-mode validation.

## Key Findings & Insights

- **Severe Legacy Flagging Blind Spot:** `isFlaggedFraud` flagged only 16 `TRANSFER` transactions (`100.0%` precision, `0.1948%` recall), missing 8,197 fraud cases (`99.8052%`) and 11.98B (`99.3548%`) in financial exposure.
- **Total Fraud Isolation in Two Channels:** 100% of confirmed fraud occurs in `CASH_OUT` (`4,116` cases, `0.1840%` rate) and `TRANSFER` (`4,097` cases, `0.7688%` rate), while `PAYMENT`, `CASH_IN`, and `DEBIT` (`56.46%` of all transactions) exhibit zero fraud.
- **Extreme Loss Skew in `1M–10M` & `10M` Cap Cases:** Transactions between `1M` and `10M` represent `2.01%` of total volume yet account for `86.76%` (`10.46B`) of fraud losses; `287` fraud rows hit the exact `10,000,000` cap (`23.80%` of total fraud value).
- **Full-Balance Drain Fingerprint:** `97.55%` of fraud cases (`8,012` of `8,213`) drain the sender account to `0.0`, and `8,008` cases (`97.50%`) satisfy `oldbalanceOrg == amount` exactly, yielding `100.0%` precision and `97.50%` recall in dataset simulation.
- **Off-Peak Persistence & Two-Stage Laundering Chains:** Fraud volume remains steady (`274–375` cases/hour) across all 24 hours even as legitimate traffic drops at night, driving the `00:00–05:59` fraud rate to `4.6222%` (`61.9x` higher than afternoon `0.0747%`, peaking at `22.08%` at `03:00`), alongside `4,272` exact `(step, amount)` matches between `TRANSFER` and `CASH_OUT` fraud.

| Finding | Evidence / Metric | Interpretation |
|---|---|---|
| Legacy Rule Leakage | `16 / 8,213` detected (`0.1948%` recall; `0.6452%` value) | Existing rule is overly narrow, ignores `CASH_OUT`, and leaves `11.98B` unflagged |
| Channel Concentration | `4,097` `TRANSFER` (`0.77%`) + `4,116` `CASH_OUT` (`0.18%`); `0` in other 3 channels | Screening can safely exclude `PAYMENT`, `CASH_IN`, and `DEBIT` (`3.59M` tx) |
| High-Tier Loss Skew | `1M–10M`: `86.76%` fraud value (`10.46B`); `> 200K`: `98.15%` (`11.83B`) | Prioritizing high-value tiers captures nearly all monetary exposure |
| Account Drain Signal | `8,008` cases (`97.50%` recall, `0` simulated FP) with `oldbalanceOrg == amount` | Multi-signal drain detection outperforms naive `TRANSFER > 200K` (`406,370` FP) |
| Off-Peak Risk Spike | `00–05` rate `4.6222%` vs. `12–17` rate `0.0747%` (`chi2 = 78,303.61`) | Constant attacker activity against low overnight traffic justifies adaptive off-peak controls |

## Reporting & Business Recommendations

Replacing single-threshold rules with a multi-signal decision architecture can raise fraud detection recall from `0.19%` toward `97.50%+` while avoiding the `406,370` false-positive alert burden generated by naive `TRANSFER > 200K` thresholds. Because all findings derive from PaySim synthetic data, production deployment must be calibrated via shadow-mode backtesting to ensure legitimate full-balance withdrawals are handled through step-up verification rather than hard blocks.

1. **Deploy Multi-Signal Account Drain Rules on `TRANSFER` & `CASH_OUT` (P1 — Weeks 1–2):** Trigger step-up authentication (OTP/biometrics) or temporary holds when `type IN {'TRANSFER', 'CASH_OUT'}`, withdrawal ratio `amount / oldbalanceOrg >= 99%`, and `newbalanceOrig == 0`, while excluding zero-fraud channels (`PAYMENT`, `CASH_IN`, `DEBIT`).
2. **Establish Dedicated Monitoring for High-Value `>= 1M` & `10M` Cap Transfers (P1 — Weeks 2–3):** Add explicit alerting for `TRANSFER >= 1M`—specifically targeting accounts with `oldbalanceOrg > 10M` executing exact `10,000,000` transfers—to capture the `205` non-drain fraud cases (~`1.51B`) missed by full-drain rules.
3. **Apply Off-Peak (`00:00–05:59`) Velocity & Two-Stage Chain Controls (P2 — Weeks 3–5):** Introduce short cooling-off checks or velocity limits on `CASH_OUT` requests matching incoming `TRANSFER` amounts within the same 1-hour window, with stricter sensitivity during `00:00–05:59`.
4. **Execute 14–30 Day Shadow-Mode Production Calibration (P2 — Weeks 4–8):** Run candidate rules passively on live production traffic to measure true false-positive rates, customer friction, and alert-to-investigation ratios before enabling automated enforcement.

## Analysis Presentation

An executive 15-slide presentation deck was created to communicate the audit findings, statistical evidence, rule simulation benchmarks, and 90-day remediation roadmap to financial risk, anti-fraud operations, and rule-engineering stakeholders.

- **Deck Scope & Visual Architecture:** 15 dark-mode widescreen slides (`1920 x 1080`) covering Executive Summary, Problem Statement, Dataset Scope, Data Quality, Methodology, Channel/Tier/Temporal Findings, Rule Comparison, Action Plan, and Statistical Appendix.
- **PowerPoint Presentation Deliverable:** [Mobile_Money_Fraud_Rule_Flagging_Gap_Analysis.pptx](presentation/Mobile_Money_Fraud_Rule_Flagging_Gap_Analysis.pptx) (verified 15-slide `.pptx` present in `presentation/`).
- **PDF Deliverable Note:** Although referenced in [10. Data Analysis Presentation.md](reports/10.%20Data%20Analysis%20Presentation.md), a `.pdf` export is not currently present in `presentation/`. Export `Mobile_Money_Fraud_Rule_Flagging_Gap_Analysis.pptx` to PDF if a standalone PDF handout is needed.

## Reproducibility & Execution

The Star Schema CSVs and pre-computed JSON summaries are committed in the repository so the Power BI dashboard can be opened and inspected immediately. To re-run the full Python profiling, feature engineering, and statistical pipeline from scratch, place the original PaySim log (`PS_20174392719_1491204439457_log.csv`, excluded from Git due to its 470.67 MB size) inside `dataset/`. Note that [01_profile_data.py](script/01_profile_data.py) and [02_clean_transform_analyze.py](script/02_clean_transform_analyze.py) reside in `script/` while internally writing JSON outputs to `scripts/` relative to the repository root, so ensure `scripts/` exists if executing them directly.

1. **Create a Python virtual environment and install dependencies:**
   ```bash
   python -m venv .venv
   # Windows PowerShell: .\.venv\Scripts\Activate.ps1
   pip install pandas numpy scipy pyarrow
   ```
2. **Run data profiling and analytical feature engineering (requires raw CSV in `dataset/`):**
   ```bash
   mkdir scripts
   python script/01_profile_data.py
   python script/02_clean_transform_analyze.py
   ```
3. **Regenerate the native Power BI Project (`.pbip`) if modifying Star Schema tables or visuals:**
   ```bash
   python dashboard/power_bi/generate_pbip.py
   ```
4. **Open and refresh the interactive dashboard:**
   Open [Mobile_Money_Fraud_Rule_Flagging_Gap_Analysis.pbip](dashboard/power_bi/Mobile_Money_Fraud_Rule_Flagging_Gap_Analysis.pbip) in **Microsoft Power BI Desktop** (`2.160.1151.0` or newer) and click **Refresh** to reload the Star Schema CSVs from `dataset/`.

## Contributing

Contributions to refine analytical rules, extend statistical validation, or enhance Power BI visuals are welcome. Please follow this workflow when submitting changes:

1. Fork the repository.
2. Create a feature branch for your change (`git checkout -b feat/your-improvement`).
3. Make your changes to scripts, reports, or Power BI definitions.
4. Validate or test your changes against the Star Schema outputs and verify zero broken references.
5. Commit and push the branch to your fork.
6. Open a pull request with a clear explanation of the analytical or visual improvements.

## License

This project is licensed under the MIT License.
See the [LICENSE](LICENSE) file for details.

## Author & Contact

**Yohanes Dimas Pratama**

- GitHub: [github.com/weztcy](https://github.com/weztcy)
- Portfolio: [yohanesdimas.com](https://yohanesdimas.com)
- LinkedIn: [linkedin.com/in/yohanes-dimas](https://www.linkedin.com/in/yohanes-dimas)
