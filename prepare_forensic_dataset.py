import os
import pandas as pd

SOURCE = "trade_log_20260723_205402.csv"
OUTPUT = "data/forensic_trades_real.csv"

if not os.path.exists(SOURCE):
    print(f"[ERROR] Source file not found: {SOURCE}")
    raise SystemExit(1)

df = pd.read_csv(SOURCE)

rename_map = {
    "action": "Direction",
    "pnl": "PnL",
    "atr": "ATR",
    "adx": "ADX"
}
df = df.rename(columns=rename_map)

required = ["trade_id", "Direction", "ATR", "ADX", "PnL"]
missing = [c for c in required if c not in df.columns]
if missing:
    print("[ERROR] Missing columns:", missing)
    raise SystemExit(1)

df = df.sort_values("trade_id").reset_index(drop=True)

split_index = int(len(df) * 0.70)

df["Dataset"] = "IS"
df.loc[split_index:, "Dataset"] = "OOS"

output = df[["Dataset", "Direction", "ATR", "ADX", "PnL"]]

os.makedirs("data", exist_ok=True)
output.to_csv(OUTPUT, index=False)

print("===================================")
print("Forensic Dataset Prepared")
print("===================================")
print(f"Total Trades : {len(output)}")
print(f"IS Trades    : {(output['Dataset']=='IS').sum()}")
print(f"OOS Trades   : {(output['Dataset']=='OOS').sum()}")
print(f"Saved to     : {OUTPUT}")
