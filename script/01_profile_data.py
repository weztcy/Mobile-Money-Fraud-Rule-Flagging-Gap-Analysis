import json
import os
import numpy as np
import pandas as pd

RAW_PATH = os.path.join("dataset", "PS_20174392719_1491204439457_log.csv")
OUT_JSON = os.path.join("scripts", "profile_summary.json")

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

print("Loading CSV...")
df = pd.read_csv(RAW_PATH, dtype=dtypes)
n_rows, n_cols = df.shape
print(f"Loaded {n_rows:,} rows x {n_cols} cols")

# Missing & duplicate assessment
null_counts = df.isna().sum().to_dict()
exact_dupes = int(df.duplicated().sum())
# Near-duplicate without step? Or with same step, type, amount, nameOrig, nameDest
key_dupes = int(df.duplicated(subset=["step", "type", "amount", "nameOrig", "nameDest"]).sum())

# Prefix & uniqueness
orig_prefix = df["nameOrig"].str[0].value_counts(dropna=False).to_dict()
dest_prefix = df["nameDest"].str[0].value_counts(dropna=False).to_dict()
n_unique_orig = int(df["nameOrig"].nunique())
n_unique_dest = int(df["nameDest"].nunique())
self_transfers = int((df["nameOrig"] == df["nameDest"]).sum())

# Numeric stats
num_cols = ["step", "amount", "oldbalanceOrg", "newbalanceOrig", "oldbalanceDest", "newbalanceDest"]
num_stats = {}
for c in num_cols:
    s = df[c]
    q = s.quantile([0.01, 0.05, 0.25, 0.50, 0.75, 0.90, 0.95, 0.99, 0.999]).to_dict()
    iqr = float(q[0.75] - q[0.25])
    upper_fence = float(q[0.75] + 1.5 * iqr)
    lower_fence = float(q[0.25] - 1.5 * iqr)
    num_stats[c] = {
        "min": float(s.min()),
        "max": float(s.max()),
        "mean": float(s.mean()),
        "std": float(s.std()),
        "sum": float(s.sum()),
        "zeros": int((s == 0).sum()),
        "negatives": int((s < 0).sum()),
        "q01": float(q[0.01]),
        "q05": float(q[0.05]),
        "q25": float(q[0.25]),
        "median": float(q[0.50]),
        "q75": float(q[0.75]),
        "q90": float(q[0.90]),
        "q95": float(q[0.95]),
        "q99": float(q[0.99]),
        "q999": float(q[0.999]),
        "iqr": iqr,
        "iqr_upper_outliers": int((s > upper_fence).sum()),
        "iqr_lower_outliers": int((s < lower_fence).sum()),
    }

# Balance equation & validity checks
is_cash_in = df["type"] == "CASH_IN"
# For outflow types (PAYMENT, TRANSFER, CASH_OUT, DEBIT): expected newbalanceOrig = oldbalanceOrg - amount (if sufficient)
orig_diff_outflow = (df["newbalanceOrig"] + df["amount"] - df["oldbalanceOrg"]).abs()
orig_diff_cash_in = (df["oldbalanceOrg"] + df["amount"] - df["newbalanceOrig"]).abs()
orig_discrepancy = np.where(is_cash_in, orig_diff_cash_in, orig_diff_outflow)
orig_exact_zero_err = int((orig_discrepancy < 0.01).sum())

# Dest balance discrepancy
dest_diff_outflow = (df["oldbalanceDest"] + df["amount"] - df["newbalanceDest"]).abs()
dest_diff_cash_in = (df["oldbalanceDest"] - df["amount"] - df["newbalanceDest"]).abs()
dest_discrepancy = np.where(is_cash_in, dest_diff_cash_in, dest_diff_outflow)
dest_exact_zero_err = int((dest_discrepancy < 0.01).sum())

# Check merchant vs customer dest balances
is_merchant_dest = df["nameDest"].str.startswith("M")
merchant_nonzero_bal = int(((is_merchant_dest) & ((df["oldbalanceDest"] != 0) | (df["newbalanceDest"] != 0))).sum())

# Check zero-balance anomaly among fraud vs non-fraud
# Specifically: oldbalanceOrg == 0 & newbalanceOrig == 0 & amount > 0
zero_orig_bal_tx = (df["oldbalanceOrg"] == 0) & (df["newbalanceOrig"] == 0) & (df["amount"] > 0)
zero_dest_bal_tx = (df["oldbalanceDest"] == 0) & (df["newbalanceDest"] == 0) & (df["amount"] > 0)

# Account drain: newbalanceOrig == 0 & oldbalanceOrg > 0
account_drain = (df["oldbalanceOrg"] > 0) & (df["newbalanceOrig"] == 0)

# Group by type
type_summary = []
for t, g in df.groupby("type", observed=True):
    n = len(g)
    f_cnt = int(g["isFraud"].sum())
    fl_cnt = int(g["isFlaggedFraud"].sum())
    amt_sum = float(g["amount"].sum())
    f_amt_sum = float(g.loc[g["isFraud"] == 1, "amount"].sum())
    fl_amt_sum = float(g.loc[g["isFlaggedFraud"] == 1, "amount"].sum())
    type_summary.append({
        "type": str(t),
        "tx_count": int(n),
        "tx_share_pct": round(n / n_rows * 100, 4),
        "total_amount": amt_sum,
        "amount_share_pct": round(amt_sum / float(df["amount"].sum()) * 100, 4),
        "avg_amount": float(g["amount"].mean()),
        "median_amount": float(g["amount"].median()),
        "fraud_count": f_cnt,
        "fraud_rate_pct": round(f_cnt / n * 100, 6),
        "fraud_amount": f_amt_sum,
        "flagged_count": fl_cnt,
        "flagged_amount": fl_amt_sum,
    })

# Fraud-only detailed analysis
fraud_df = df[df["isFraud"] == 1]
non_fraud_df = df[df["isFraud"] == 0]
flagged_df = df[df["isFlaggedFraud"] == 1]

# Check overlap between isFraud and isFlaggedFraud
confusion = pd.crosstab(df["isFraud"], df["isFlaggedFraud"]).to_dict()

# Check TRANSFER > 200,000
transfer_gt_200k = df[(df["type"] == "TRANSFER") & (df["amount"] > 200000)]
transfer_gt_200k_fraud = int(transfer_gt_200k["isFraud"].sum())
transfer_gt_200k_flagged = int(transfer_gt_200k["isFlaggedFraud"].sum())

# Fraud TRANSFER vs CASH_OUT pairing by step & amount
fraud_transfers = fraud_df[fraud_df["type"] == "TRANSFER"]
fraud_cashouts = fraud_df[fraud_df["type"] == "CASH_OUT"]
paired_exact = pd.merge(
    fraud_transfers[["step", "amount", "nameOrig", "nameDest"]],
    fraud_cashouts[["step", "amount", "nameOrig", "nameDest"]],
    on=["step", "amount"],
    suffixes=("_tr", "_co")
)

# Step temporal breakdown (hourly & daily 24h cycle)
df["day"] = ((df["step"] - 1) // 24) + 1
df["hour_of_day"] = (df["step"] - 1) % 24
daily_summary = (
    df.groupby("day")
    .agg(
        tx_count=("amount", "size"),
        total_amount=("amount", "sum"),
        fraud_count=("isFraud", "sum"),
        fraud_amount=("amount", lambda s: s[df.loc[s.index, "isFraud"] == 1].sum()),
        flagged_count=("isFlaggedFraud", "sum"),
    )
    .reset_index()
    .to_dict(orient="records")
)
hourly_summary = (
    df.groupby("hour_of_day")
    .agg(
        tx_count=("amount", "size"),
        total_amount=("amount", "sum"),
        fraud_count=("isFraud", "sum"),
        fraud_amount=("amount", lambda s: s[df.loc[s.index, "isFraud"] == 1].sum()),
        flagged_count=("isFlaggedFraud", "sum"),
    )
    .reset_index()
    .to_dict(orient="records")
)

# Check if step 743 is partial day
step_743_day = int(((743 - 1) // 24) + 1)
steps_per_day = df.groupby("day")["step"].nunique().to_dict()

summary = {
    "rows": n_rows,
    "cols": n_cols,
    "columns": list(df.columns[:11]),
    "null_counts": {k: int(v) for k, v in null_counts.items()},
    "exact_duplicates": exact_dupes,
    "key_duplicates_step_type_amt_orig_dest": key_dupes,
    "orig_prefix": {str(k): int(v) for k, v in orig_prefix.items()},
    "dest_prefix": {str(k): int(v) for k, v in dest_prefix.items()},
    "n_unique_orig": n_unique_orig,
    "n_unique_dest": n_unique_dest,
    "self_transfers": self_transfers,
    "numeric_stats": num_stats,
    "balance_checks": {
        "orig_exact_match_count": orig_exact_zero_err,
        "orig_discrepancy_count": int(n_rows - orig_exact_zero_err),
        "orig_discrepancy_pct": round((n_rows - orig_exact_zero_err) / n_rows * 100, 4),
        "dest_exact_match_count": dest_exact_zero_err,
        "dest_discrepancy_count": int(n_rows - dest_exact_zero_err),
        "dest_discrepancy_pct": round((n_rows - dest_exact_zero_err) / n_rows * 100, 4),
        "merchant_dest_count": int(is_merchant_dest.sum()),
        "merchant_nonzero_bal": merchant_nonzero_bal,
        "zero_orig_bal_tx_all": int(zero_orig_bal_tx.sum()),
        "zero_orig_bal_tx_fraud": int(zero_orig_bal_tx[df["isFraud"] == 1].sum()),
        "zero_dest_bal_tx_all": int(zero_dest_bal_tx.sum()),
        "zero_dest_bal_tx_fraud": int(zero_dest_bal_tx[df["isFraud"] == 1].sum()),
        "account_drain_all": int(account_drain.sum()),
        "account_drain_fraud": int(account_drain[df["isFraud"] == 1].sum()),
    },
    "type_summary": type_summary,
    "fraud_overview": {
        "total_fraud": int(len(fraud_df)),
        "fraud_rate_pct": round(len(fraud_df) / n_rows * 100, 6),
        "total_fraud_amount": float(fraud_df["amount"].sum()),
        "total_amount_all": float(df["amount"].sum()),
        "fraud_amount_share_pct": round(float(fraud_df["amount"].sum()) / float(df["amount"].sum()) * 100, 4),
        "fraud_avg_amount": float(fraud_df["amount"].mean()),
        "fraud_median_amount": float(fraud_df["amount"].median()),
        "fraud_max_amount": float(fraud_df["amount"].max()),
        "fraud_min_amount": float(fraud_df["amount"].min()),
        "non_fraud_avg_amount": float(non_fraud_df["amount"].mean()),
        "non_fraud_median_amount": float(non_fraud_df["amount"].median()),
        "total_flagged": int(len(flagged_df)),
        "flagged_recall_pct": round(int(df[(df["isFraud"] == 1) & (df["isFlaggedFraud"] == 1)].shape[0]) / len(fraud_df) * 100, 4),
        "flagged_amount_sum": float(flagged_df["amount"].sum()),
        "flagged_amount_share_of_fraud_pct": round(float(flagged_df["amount"].sum()) / float(fraud_df["amount"].sum()) * 100, 4),
        "flagged_min_amount": float(flagged_df["amount"].min()),
        "flagged_max_amount": float(flagged_df["amount"].max()),
        "flagged_types": flagged_df["type"].value_counts().to_dict(),
        "confusion_isFraud_vs_isFlaggedFraud": {str(k): {str(ik): int(iv) for ik, iv in v.items()} for k, v in confusion.items()},
        "transfer_gt_200k_count": int(len(transfer_gt_200k)),
        "transfer_gt_200k_fraud": transfer_gt_200k_fraud,
        "transfer_gt_200k_flagged": transfer_gt_200k_flagged,
        "fraud_transfer_count": int(len(fraud_transfers)),
        "fraud_cashout_count": int(len(fraud_cashouts)),
        "fraud_paired_step_amount_rows": int(len(paired_exact)),
        "fraud_amount_10M_cap_count": int((fraud_df["amount"] == 10000000.0).sum()),
    },
    "steps_per_day": {str(k): int(v) for k, v in steps_per_day.items()},
    "daily_summary": daily_summary,
    "hourly_summary": hourly_summary,
}

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2)

print("Saved profile_summary.json successfully!")
