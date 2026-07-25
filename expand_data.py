import pandas as pd
import numpy as np
import os

def expand_trading_data(filename="data/forensic_trades_synthetic.csv"):
    print("--- Expanding Synthetic Test Data ---")
    
    if os.path.exists(filename):
        df = pd.read_csv(filename)
        print(f"[INFO] Loaded existing synthetic trades: {len(df)}")
    else:
        df = pd.DataFrame(columns=['Dataset', 'Trend', 'Direction', 'ATR', 'ADX', 'PnL'])
        print("[INFO] Creating fresh synthetic dataset.")

    np.random.seed(42)
    new_trades = []
    
    for _ in range(50):
        new_trades.append({
            'Dataset': 'OOS',
            'Trend': np.random.choice(['Bullish', 'Bearish', 'Ranging']),
            'Direction': np.random.choice(['BUY', 'SELL']),
            'ATR': round(np.random.uniform(0.5, 3.5), 2),
            'ADX': round(np.random.uniform(18, 45), 2),
            'PnL': round(np.random.normal(loc=0.15, scale=1.2), 2)
        })
        
    df_new = pd.DataFrame(new_trades)
    combined_df = pd.concat([df, df_new], ignore_index=True)
    
    os.makedirs("data", exist_ok=True)
    combined_df.to_csv(filename, index=False)
    print(f"[SUCCESS] Added 50 synthetic test trades. Total synthetic trades: {len(combined_df)}")

if __name__ == "__main__":
    expand_trading_data()
