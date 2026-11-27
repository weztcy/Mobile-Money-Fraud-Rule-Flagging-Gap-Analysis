import json
import os
import numpy as np
import pandas as pd
from scipy import stats

RAW_PATH = os.path.join("dataset", "PS_20174392719_1491204439457_log.csv")
PARQUET_OUT = os.path.join("dataset", "paysim_cleaned_enriched.parquet")
FACT_HOURLY_OUT = os.path.join("dataset", "paysim_fact_hourly_channel.csv")
FACT_FRAUD_OUT = os.path.join("dataset", "paysim_fact_fraud_cases.csv")
DIM_STEP_OUT = os.path.join("dataset", "paysim_dim_step.csv")
DIM_CHANNEL_OUT = os.path.join("dataset", "paysim_dim_channel.csv")
DIM_TIER_OUT = os.path.join("dataset", "paysim_dim_amount_tier.csv")
ANALYSIS_JSON = os.path.join("scripts", "analysis_results.json")

dtypes = {
    "step": "int32",
    "type": "category",
    "amount": "float64",
    "nameOrig": "string",
    "oldbalanceOrg": "float64",
    "newbalanceOrig": "float64",
    "nameDest": "string",
    "oldbalanceDest": "float64",
    "newbalanceDest": "float64",
    "isFraud": "int8",
    "isFlaggedFraud": "int8",
}

print("Reading raw CSV...")
df = pd.read_csv(RAW_PATH, dtype=dtypes)

# 1. Cleaning validation & rule flags (no row deletions because 0 nulls, 0 dupes, 0 negatives;
#    16 zero-amount rows are retained and flagged because all 16 are confirmed isFraud=1!)
zero_amt_mask = df["amount"] == 0.0
zero_amt_fraud = int(df.loc[zero_amt_mask, "isFraud"].sum())

# 2. Feature Engineering & Derived Variables
df["day"] = (((df["step"] - 1) // 24) + 1).astype("int16")
df["hour_of_day"] = ((df["step"] - 1) % 24).astype("int8")

# Time period segment (Bahasa Indonesia labels for dashboard readiness)
def map_time_period(h):
    if 0 <= h <= 5:
        return "Dini Hari (00-05)"
    elif 6 <= h <= 11:
        return "Pagi (06-11)"
    elif 12 <= h <= 17:
        return "Siang-Sore (12-17)"
    else:
        return "Malam (18-23)"

hour_to_period = {h: map_time_period(h) for h in range(24)}
df["time_period"] = df["hour_of_day"].map(hour_to_period).astype("category")

# Dest entity type
df["dest_entity_type"] = np.where(df["nameDest"].str.startswith("M"), "Merchant", "Customer")
df["orig_entity_type"] = "Customer"

# Balance equations
is_cash_in = df["type"] == "CASH_IN"
df["orig_balance_error"] = np.where(
    is_cash_in,
    df["oldbalanceOrg"] + df["amount"] - df["newbalanceOrig"],
    df["newbalanceOrig"] + df["amount"] - df["oldbalanceOrg"],
)
df["dest_balance_error"] = np.where(
    is_cash_in,
    df["oldbalanceDest"] - df["amount"] - df["newbalanceDest"],
    df["oldbalanceDest"] + df["amount"] - df["newbalanceDest"],
)

df["is_account_drain"] = ((df["oldbalanceOrg"] > 0) & (df["newbalanceOrig"] == 0)).astype("int8")
df["is_orig_zero_bal_tx"] = ((df["oldbalanceOrg"] == 0) & (df["newbalanceOrig"] == 0) & (df["amount"] > 0)).astype("int8")
df["is_dest_zero_bal_tx"] = ((df["oldbalanceDest"] == 0) & (df["newbalanceDest"] == 0) & (df["amount"] > 0)).astype("int8")
df["is_gt_200k"] = (df["amount"] > 200000.0).astype("int8")
df["is_10m_cap"] = (df["amount"] == 10000000.0).astype("int8")

# Amount tier classification
bins = [-0.01, 10000, 100000, 200000, 1000000, 10000000, float("inf")]
tier_labels = [
    "1. <= 10K",
    "2. 10K - 100K",
    "3. 100K - 200K",
    "4. 200K - 1M",
    "5. 1M - 10M",
    "6. > 10M",
]
df["amount_tier"] = pd.cut(df["amount"], bins=bins, labels=tier_labels).astype("category")

# Rule Gap status
# TN: isFraud=0 & isFlaggedFraud=0
# TP: isFraud=1 & isFlaggedFraud=1
# FN: isFraud=1 & isFlaggedFraud=0
# FP: isFraud=0 & isFlaggedFraud=1
df["detection_outcome"] = np.select(
    [
        (df["isFraud"] == 1) & (df["isFlaggedFraud"] == 1),
        (df["isFraud"] == 1) & (df["isFlaggedFraud"] == 0),
        (df["isFraud"] == 0) & (df["isFlaggedFraud"] == 1),
    ],
    ["Detected (TP)", "Missed Fraud (FN)", "False Alarm (FP)"],
    default="Legitimate (TN)",
)

# Save cleaned/enriched parquet
print("Saving cleaned/enriched parquet...")
df.to_parquet(PARQUET_OUT, index=False, compression="snappy")

# 3. Build Power BI Star Schema CSVs (100% reconciled to 6.36M rows)
print("Building Star Schema CSVs for Power BI...")
# dim_step
dim_step = pd.DataFrame({"step": np.arange(1, 744, dtype="int16")})
dim_step["day"] = ((dim_step["step"] - 1) // 24) + 1
dim_step["day_label"] = "Hari " + dim_step["day"].astype(str).str.zfill(2)
dim_step["hour_of_day"] = (dim_step["step"] - 1) % 24
dim_step["hour_label"] = dim_step["hour_of_day"].astype(str).str.zfill(2) + ":00"
dim_step["time_period"] = dim_step["hour_of_day"].map(hour_to_period)
dim_step["week_num"] = ((dim_step["day"] - 1) // 7) + 1
dim_step["week_label"] = "Minggu " + dim_step["week_num"].astype(str)
dim_step["is_off_peak"] = dim_step["hour_of_day"].between(0, 6).astype("int8")
dim_step.to_csv(DIM_STEP_OUT, index=False)

# dim_channel
dim_channel = pd.DataFrame([
    {"type": "TRANSFER", "channel_group": "Transfer Antar-Akun", "fraud_eligible": 1, "sort_order": 1},
    {"type": "CASH_OUT", "channel_group": "Penarikan Tunai", "fraud_eligible": 1, "sort_order": 2},
    {"type": "CASH_IN", "channel_group": "Setoran Tunai", "fraud_eligible": 0, "sort_order": 3},
    {"type": "PAYMENT", "channel_group": "Pembayaran Merchant", "fraud_eligible": 0, "sort_order": 4},
    {"type": "DEBIT", "channel_group": "Transaksi Debit", "fraud_eligible": 0, "sort_order": 5},
])
dim_channel.to_csv(DIM_CHANNEL_OUT, index=False)

# dim_amount_tier
dim_tier = pd.DataFrame([
    {"amount_tier": "1. <= 10K", "tier_short": "<= 10K", "above_200k": 0, "sort_order": 1},
    {"amount_tier": "2. 10K - 100K", "tier_short": "10K - 100K", "above_200k": 0, "sort_order": 2},
    {"amount_tier": "3. 100K - 200K", "tier_short": "100K - 200K", "above_200k": 0, "sort_order": 3},
    {"amount_tier": "4. 200K - 1M", "tier_short": "200K - 1M", "above_200k": 1, "sort_order": 4},
    {"amount_tier": "5. 1M - 10M", "tier_short": "1M - 10M", "above_200k": 1, "sort_order": 5},
    {"amount_tier": "6. > 10M", "tier_short": "> 10M", "above_200k": 1, "sort_order": 6},
])
dim_tier.to_csv(DIM_TIER_OUT, index=False)

# fact_hourly_channel (grain: step x type x amount_tier x isFraud x isFlaggedFraud)
df["fraud_amount"] = np.where(df["isFraud"] == 1, df["amount"], 0.0)
df["flagged_amount"] = np.where(df["isFlaggedFraud"] == 1, df["amount"], 0.0)
df["missed_fraud_count"] = ((df["isFraud"] == 1) & (df["isFlaggedFraud"] == 0)).astype("int8")
df["missed_fraud_amount"] = np.where((df["isFraud"] == 1) & (df["isFlaggedFraud"] == 0), df["amount"], 0.0)
df["fraud_drain_count"] = ((df["isFraud"] == 1) & (df["is_account_drain"] == 1)).astype("int8")

fact_hourly = (
    df.groupby(["step", "type", "amount_tier", "isFraud", "isFlaggedFraud"], observed=True)
    .agg(
        tx_count=("amount", "size"),
        total_amount=("amount", "sum"),
        fraud_count=("isFraud", "sum"),
        fraud_amount=("fraud_amount", "sum"),
        flagged_count=("isFlaggedFraud", "sum"),
        flagged_amount=("flagged_amount", "sum"),
        missed_fraud_count=("missed_fraud_count", "sum"),
        missed_fraud_amount=("missed_fraud_amount", "sum"),
        account_drain_count=("is_account_drain", "sum"),
        fraud_drain_count=("fraud_drain_count", "sum"),
        orig_zero_bal_count=("is_orig_zero_bal_tx", "sum"),
        dest_zero_bal_count=("is_dest_zero_bal_tx", "sum"),
    )
    .reset_index()
)
fact_hourly.to_csv(FACT_HOURLY_OUT, index=False)

# fact_fraud_cases (all 8,213 fraud cases at transaction grain for detailed drill-down table & pattern analytics)
fraud_cases = df[df["isFraud"] == 1].copy()
fraud_cases = fraud_cases[[
    "step", "day", "hour_of_day", "time_period", "type", "amount", "amount_tier",
    "nameOrig", "oldbalanceOrg", "newbalanceOrig", "nameDest", "oldbalanceDest", "newbalanceDest",
    "orig_balance_error", "dest_balance_error", "is_account_drain", "is_dest_zero_bal_tx",
    "is_gt_200k", "is_10m_cap", "isFraud", "isFlaggedFraud", "detection_outcome"
]].sort_values(["amount", "step"], ascending=[False, True])
fraud_cases.to_csv(FACT_FRAUD_OUT, index=False)
print(f"Saved fact_hourly ({len(fact_hourly):,} rows) and fact_fraud_cases ({len(fraud_cases):,} rows).")

# 4. Deep EDA & Statistical Analysis (Stage 6 & Stage 7)
print("Running statistical & analytical calculations...")
tier_summary = []
for tier, g in df.groupby("amount_tier", observed=True):
    n = int(len(g))
    fc = int(g["isFraud"].sum())
    fl = int(g["isFlaggedFraud"].sum())
    amt = float(g["amount"].sum())
    famt = float(g["fraud_amount"].sum())
    tier_summary.append({
        "amount_tier": str(tier),
        "tx_count": n,
        "tx_share_pct": round(n / len(df) * 100, 4),
        "total_amount": amt,
        "fraud_count": fc,
        "fraud_rate_pct": round(fc / n * 100, 4) if n > 0 else 0.0,
        "fraud_amount": famt,
        "fraud_amount_share_pct": round(famt / float(fraud_cases["amount"].sum()) * 100, 4),
        "flagged_count": fl,
        "flagged_recall_pct": round(fl / fc * 100, 4) if fc > 0 else 0.0,
    })

# Time period summary
period_summary = []
for p, g in df.groupby("time_period", observed=True):
    n = int(len(g))
    fc = int(g["isFraud"].sum())
    fl = int(g["isFlaggedFraud"].sum())
    amt = float(g["amount"].sum())
    famt = float(g["fraud_amount"].sum())
    period_summary.append({
        "time_period": str(p),
        "tx_count": n,
        "tx_share_pct": round(n / len(df) * 100, 4),
        "total_amount": amt,
        "fraud_count": fc,
        "fraud_rate_pct": round(fc / n * 100, 4),
        "fraud_amount": famt,
        "flagged_count": fl,
    })

# Statistical tests on TRANSFER + CASH_OUT subset (fraud-eligible channels: n = 2,770,409)
eligible = df[df["type"].isin(["TRANSFER", "CASH_OUT"])]
el_fraud = eligible[eligible["isFraud"] == 1]
el_legit = eligible[eligible["isFraud"] == 0]

# Mann-Whitney U test on amount (fraud vs legit in eligible channels)
u_stat, u_pval = stats.mannwhitneyu(el_fraud["amount"], el_legit["amount"], alternative="two-sided")

# Chi-square test: channel (TRANSFER vs CASH_OUT) vs isFraud
ct_channel = pd.crosstab(eligible["type"].astype(str), eligible["isFraud"])
chi2_ch, p_ch, dof_ch, _ = stats.chi2_contingency(ct_channel)

# Chi-square test: account drain vs isFraud in eligible channels
ct_drain = pd.crosstab(eligible["is_account_drain"], eligible["isFraud"])
chi2_dr, p_dr, dof_dr, _ = stats.chi2_contingency(ct_drain)
drain_rate_fraud = float(el_fraud["is_account_drain"].mean() * 100)
drain_rate_legit = float(el_legit["is_account_drain"].mean() * 100)

# Chi-square test: off-peak (0-6) vs active hours (7-23) vs isFraud (all tx)
is_offpeak_all = df["hour_of_day"].between(0, 6)
ct_offpeak = pd.crosstab(is_offpeak_all, df["isFraud"])
chi2_op, p_op, dof_op, _ = stats.chi2_contingency(ct_offpeak)
offpeak_tx = int(is_offpeak_all.sum())
offpeak_fraud = int(df.loc[is_offpeak_all, "isFraud"].sum())
peak_tx = int((~is_offpeak_all).sum())
peak_fraud = int(df.loc[~is_offpeak_all, "isFraud"].sum())

# Correlation analysis (Point-biserial / Pearson on numeric features vs isFraud in eligible channels)
corr_cols = ["amount", "oldbalanceOrg", "newbalanceOrig", "oldbalanceDest", "newbalanceDest", "is_account_drain", "is_gt_200k", "hour_of_day"]
corr_with_fraud = {}
for c in corr_cols:
    r, p = stats.pearsonr(eligible[c].astype(float), eligible["isFraud"].astype(float))
    corr_with_fraud[c] = {"pearson_r": round(float(r), 6), "p_value": float(p)}

# Compare rule scenarios (What-if analytical benchmarks grounded in observed data)
# Baseline rule: isFlaggedFraud (16 TP, 0 FP)
# Rule A: TRANSFER/CASH_OUT with Account Drain (oldbalanceOrg > 0 & newbalanceOrig == 0 & amount > 0)
# Rule B: TRANSFER/CASH_OUT with exact full balance drain (oldbalanceOrg == amount & newbalanceOrig == 0 & amount > 0)
exact_full_drain = (df["type"].isin(["TRANSFER", "CASH_OUT"])) & (df["oldbalanceOrg"] > 0) & (df["newbalanceOrig"] == 0) & ((df["oldbalanceOrg"] - df["amount"]).abs() < 0.01)
any_drain_elig = (df["type"].isin(["TRANSFER", "CASH_OUT"])) & (df["oldbalanceOrg"] > 0) & (df["newbalanceOrig"] == 0) & (df["amount"] > 0)

def eval_rule(mask, name):
    tp = int((mask & (df["isFraud"] == 1)).sum())
    fp = int((mask & (df["isFraud"] == 0)).sum())
    fn = int((~mask & (df["isFraud"] == 1)).sum())
    amt_tp = float(df.loc[mask & (df["isFraud"] == 1), "amount"].sum())
    prec = tp / (tp + fp) * 100 if (tp + fp) > 0 else 0.0
    rec = tp / (tp + fn) * 100 if (tp + fn) > 0 else 0.0
    return {
        "rule_name": name,
        "flagged_total": tp + fp,
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision_pct": round(prec, 4),
        "recall_pct": round(rec, 4),
        "fraud_amount_captured": amt_tp,
        "fraud_amount_captured_pct": round(amt_tp / float(fraud_cases["amount"].sum()) * 100, 4),
    }

rule_scenarios = [
    eval_rule(df["isFlaggedFraud"] == 1, "Existing Rule (isFlaggedFraud)"),
    eval_rule((df["type"] == "TRANSFER") & (df["amount"] > 200000), "Threshold Rule (TRANSFER > 200K)"),
    eval_rule(any_drain_elig, "Account Drain (TRANSFER/CASH_OUT, newOrig=0)"),
    eval_rule(exact_full_drain, "Exact Full-Balance Drain (oldOrig == amount)"),
    eval_rule(exact_full_drain & (df["amount"] > 200000), "Exact Full-Balance Drain & > 200K"),
]

# Top 10 fraud destinations / repeat destinations
dest_fraud_counts = fraud_cases["nameDest"].value_counts()
repeat_fraud_dests = int((dest_fraud_counts > 1).sum())
max_fraud_dest_hits = int(dest_fraud_counts.max())

# Check zero-amount fraud rows
zero_amt_fraud_details = fraud_cases[fraud_cases["amount"] == 0.0][["step", "type", "nameOrig", "oldbalanceOrg", "nameDest", "isFlaggedFraud"]].to_dict(orient="records")

results = {
    "zero_amount_total": int(zero_amt_mask.sum()),
    "zero_amount_fraud": zero_amt_fraud,
    "zero_amount_fraud_details": zero_amt_fraud_details,
    "tier_summary": tier_summary,
    "period_summary": period_summary,
    "statistical_tests": {
        "mann_whitney_amount_eligible": {
            "u_stat": float(u_stat),
            "p_value": float(u_pval),
            "fraud_median": float(el_fraud["amount"].median()),
            "legit_median": float(el_legit["amount"].median()),
        },
        "chi2_channel_transfer_vs_cashout": {
            "chi2": float(chi2_ch),
            "p_value": float(p_ch),
            "dof": int(dof_ch),
            "transfer_fraud_rate_pct": round(float(eligible[eligible["type"] == "TRANSFER"]["isFraud"].mean() * 100), 4),
            "cashout_fraud_rate_pct": round(float(eligible[eligible["type"] == "CASH_OUT"]["isFraud"].mean() * 100), 4),
        },
        "chi2_account_drain_eligible": {
            "chi2": float(chi2_dr),
            "p_value": float(p_dr),
            "dof": int(dof_dr),
            "fraud_drain_pct": round(drain_rate_fraud, 4),
            "legit_drain_pct": round(drain_rate_legit, 4),
        },
        "chi2_offpeak_vs_peak_all": {
            "chi2": float(chi2_op),
            "p_value": float(p_op),
            "dof": int(dof_op),
            "offpeak_tx": offpeak_tx,
            "offpeak_fraud": offpeak_fraud,
            "offpeak_fraud_rate_pct": round(offpeak_fraud / offpeak_tx * 100, 4),
            "peak_tx": peak_tx,
            "peak_fraud": peak_fraud,
            "peak_fraud_rate_pct": round(peak_fraud / peak_tx * 100, 4),
        },
    },
    "correlations_eligible": corr_with_fraud,
    "rule_scenarios": rule_scenarios,
    "repeat_fraud_dest_accounts": repeat_fraud_dests,
    "max_fraud_dest_hits": max_fraud_dest_hits,
    "top_10_fraud_cases": fraud_cases.head(10)[["step", "day", "hour_of_day", "type", "amount", "nameOrig", "oldbalanceOrg", "newbalanceOrig", "nameDest", "isFlaggedFraud"]].to_dict(orient="records"),
    "flagged_16_cases": df[df["isFlaggedFraud"] == 1][["step", "day", "hour_of_day", "type", "amount", "nameOrig", "oldbalanceOrg", "newbalanceOrig", "nameDest", "oldbalanceDest", "newbalanceDest", "isFraud"]].sort_values("amount", ascending=False).to_dict(orient="records"),
}

with open(ANALYSIS_JSON, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

print("All analysis and star-schema exports complete!")
