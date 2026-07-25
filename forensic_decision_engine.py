import os
import pandas as pd
import numpy as np

def run_decision_engine(csv_filename="data/forensic_trades_real.csv"):
    print(f"--- Starting Forensic Decision Engine (Target: {csv_filename}) ---")

    if not os.path.exists(csv_filename):
        print(f"[ERROR] File not found: {csv_filename}")
        return

    df = pd.read_csv(csv_filename)

    rename_map = {
        "action": "Direction",
        "pnl": "PnL",
        "atr": "ATR",
        "adx": "ADX"
    }
    df = df.rename(columns=rename_map)

    required = ["Direction", "ATR", "ADX", "PnL"]
    for col in required:
        if col not in df.columns:
            print(f"[ERROR] Missing required column: {col}")
            return

    if "Dataset" in df.columns:
        analysis_df = df[df["Dataset"].astype(str).str.upper() == "OOS"].copy()
        print(f"[INFO] Loaded {len(df)} trades. Using {len(analysis_df)} OOS trades.")
    else:
        print("[INFO] Dataset column not found. Running analysis on all trades.")
        analysis_df = df.copy()

    if analysis_df.empty:
        print("[WARNING] No trades available for analysis.")
        return

    analysis_df["ADX_Bucket"] = pd.cut(
        analysis_df["ADX"],
        bins=[0,25,30,40,100],
        labels=["20-25","25-30","30-40","40+"],
        right=False
    )

    summary = analysis_df.groupby(
        ["Direction","ADX_Bucket"],
        observed=True
    ).agg(
        Trades=("PnL","count"),
        Net_PnL=("PnL","sum"),
        Mean_PnL=("PnL","mean"),
        Gross_Profit=("PnL", lambda x: x[x>0].sum()),
        Gross_Loss=("PnL", lambda x: abs(x[x<0].sum())),
        Win_Rate=("PnL", lambda x: (x>0).mean()*100)
    ).reset_index()

    summary["Profit_Factor"] = np.where(
        summary["Gross_Loss"]==0,
        summary["Gross_Profit"],
        summary["Gross_Profit"]/summary["Gross_Loss"]
    )

    summary["Expectancy"] = summary["Mean_PnL"]

    def confidence(n):
        if n < 10:
            return "Low"
        elif n < 30:
            return "Medium"
        return "High"

    summary["Confidence"] = summary["Trades"].apply(confidence)

    decisions = []
    reasons = []

    for _, row in summary.iterrows():
        if row["Trades"] < 10:
            decisions.append("INVESTIGATE")
            reasons.append(f"Low sample size ({int(row['Trades'])} < 10)")
        elif row["Expectancy"] < 0 and row["Profit_Factor"] < 1:
            decisions.append("DISABLE")
            reasons.append("Negative Expectancy & PF < 1")
        elif row["Expectancy"] > 0 and row["Profit_Factor"] > 1.5:
            decisions.append("KEEP")
            reasons.append("Strong Expectancy & PF > 1.5")
        else:
            decisions.append("INVESTIGATE")
            reasons.append("Mixed performance metrics")

    summary["Decision"] = decisions
    summary["Reason"] = reasons

    os.makedirs("reports", exist_ok=True)
    summary.to_csv("reports/oos_real_decision_report.csv", index=False)

    print(summary)
    print("\n[PASS] Report saved to reports/oos_real_decision_report.csv")

if __name__ == "__main__":
    run_decision_engine()
